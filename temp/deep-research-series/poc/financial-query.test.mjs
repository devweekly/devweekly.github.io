import test from "node:test";
import assert from "node:assert/strict";
import {validateQuery, executeQuery, calculateDiscreteQuarter} from "./financial-query.mjs";

const context = {allowedIssuerIds:["MSFT"], allowedMetricIds:["revenue"], allowedSnapshotIds:["snap-1"], allowedSourcePolicyVersions:["policy-1"]};
const query = {issuer_ids:["MSFT"], metric_ids:["revenue"], as_of_instant:"2025-11-01T23:59:59-04:00", source_policy_version:"policy-1", data_snapshot_id:"snap-1"};
const facts = [
 {fact_id:"f1",issuer_id:"MSFT",metric_id:"revenue",public_available_at:"2025-10-29T16:00:00-04:00",source_policy_version:"policy-1",data_snapshot_id:"snap-1",value:77673},
 {fact_id:"f2",issuer_id:"MSFT",metric_id:"revenue",public_available_at:"2025-11-03T09:00:00-05:00",source_policy_version:"policy-1",data_snapshot_id:"snap-1",value:80000},
 {fact_id:"f3",issuer_id:"MSFT",metric_id:"revenue",public_available_at:null,source_policy_version:"policy-1",data_snapshot_id:"snap-1",value:70000},
 {fact_id:"f4",issuer_id:"AMZN",metric_id:"revenue",public_available_at:"2025-10-30T18:00:00-04:00",source_policy_version:"policy-1",data_snapshot_id:"snap-1",value:180169}
];

test("拒绝任意 SQL",()=>assert.throws(()=>validateQuery({...query,sql:"select * from facts"},context),/ARBITRARY_SQL_FORBIDDEN/));
test("拒绝未定义参数字段",()=>assert.throws(()=>validateQuery({...query,unexpected:"value"},context),/UNKNOWN_FIELD/));
test("拒绝重复主体参数",()=>assert.throws(()=>validateQuery({...query,issuer_ids:["MSFT","MSFT"]},context),/DUPLICATE_ISSUER_FILTER/));
test("拒绝倒置的期间范围",()=>assert.throws(()=>validateQuery({...query,period_start:"2025-12-01",period_end:"2025-11-01"},context),/INVALID_PERIOD_RANGE/));
test("缺少 As-of 时拒绝",()=>{const q={...query};delete q.as_of_instant;assert.throws(()=>validateQuery(q,context),/MISSING_AS_OF_INSTANT/);});
test("无效 As-of 拒绝",()=>assert.throws(()=>validateQuery({...query,as_of_instant:"yesterday"},context),/INVALID_AS_OF/));
test("未授权主体拒绝",()=>assert.throws(()=>validateQuery({...query,issuer_ids:["AMZN"]},context),/NOT_AUTHORIZED/));
test("未授权快照拒绝",()=>assert.throws(()=>validateQuery({...query,data_snapshot_id:"snap-2"},context),/SNAPSHOT_NOT_AUTHORIZED/));
test("As-of 之后公开的事实被过滤",()=>assert.deepEqual(executeQuery(query,context,facts).map(x=>x.fact_id),["f1"]));
test("public_available_at 未知的事实不纳入",()=>assert.equal(executeQuery(query,context,facts).some(x=>x.fact_id==="f3"),false));
test("不同主体的事实不纳入",()=>assert.equal(executeQuery(query,context,facts).some(x=>x.fact_id==="f4"),false));
test("同一主体同一口径的 YTD 可差分",()=>assert.equal(calculateDiscreteQuarter({issuer_id:"MSFT",concept_id:"rev",fiscal_year:2026,unit:"USDm",currency:"USD",dimensions_key:"{}",accounting_basis:"GAAP",period_type:"duration",value:"150000"},{issuer_id:"MSFT",concept_id:"rev",fiscal_year:2026,unit:"USDm",currency:"USD",dimensions_key:"{}",accounting_basis:"GAAP",period_type:"duration",value:"70000"}),"80000"));
test("Instant 事实不能作为 YTD 差分",()=>assert.throws(()=>calculateDiscreteQuarter({issuer_id:"MSFT",concept_id:"cash",fiscal_year:2026,unit:"USDm",currency:"USD",dimensions_key:"{}",accounting_basis:"GAAP",period_type:"instant",value:100},{issuer_id:"MSFT",concept_id:"cash",fiscal_year:2026,unit:"USDm",currency:"USD",dimensions_key:"{}",accounting_basis:"GAAP",period_type:"instant",value:90}),/INSTANT_NOT_DIFFERENCEABLE/));
test("不同维度拒绝差分",()=>assert.throws(()=>calculateDiscreteQuarter({issuer_id:"MSFT",concept_id:"rev",fiscal_year:2026,unit:"USDm",currency:"USD",dimensions_key:"segment=A",accounting_basis:"GAAP",period_type:"duration",value:100},{issuer_id:"MSFT",concept_id:"rev",fiscal_year:2026,unit:"USDm",currency:"USD",dimensions_key:"segment=B",accounting_basis:"GAAP",period_type:"duration",value:50}),/INCOMPATIBLE_YTD_FACTS/));
test("缺失数值不会被当成零",()=>assert.throws(()=>calculateDiscreteQuarter({issuer_id:"MSFT",concept_id:"rev",fiscal_year:2026,unit:"USDm",currency:"USD",dimensions_key:"{}",accounting_basis:"GAAP",period_type:"duration",value:null},{issuer_id:"MSFT",concept_id:"rev",fiscal_year:2026,unit:"USDm",currency:"USD",dimensions_key:"{}",accounting_basis:"GAAP",period_type:"duration",value:50}),/MISSING_INPUT_VALUE/));

test("季度差分使用精确十进制字符串",()=>assert.equal(calculateDiscreteQuarter({issuer_id:"MSFT",concept_id:"rev",fiscal_year:2026,unit:"USDm",currency:"USD",dimensions_key:"{}",accounting_basis:"GAAP",period_type:"duration",value:"150000.25"},{issuer_id:"MSFT",concept_id:"rev",fiscal_year:2026,unit:"USDm",currency:"USD",dimensions_key:"{}",accounting_basis:"GAAP",period_type:"duration",value:"70000.10"}),"80000.15"));
