-- Optional: external OpenAI-compatible API access for the Snowflake Notebook.
-- Replace every placeholder before running. Never commit an actual API key.
-- Execute with a role that can create secrets, network rules and external access integrations.

USE DATABASE ZINZU_POC;
USE SCHEMA ANALYTICS;

-- Replace API_HOST with the exact DNS host used by your endpoint.
-- Examples: api.openai.com or llm-gateway.example.com
CREATE OR REPLACE NETWORK RULE ZINZU_LLM_API_NETWORK_RULE
    MODE = EGRESS
    TYPE = HOST_PORT
    VALUE_LIST = ('<API_HOST>:443');

-- Run the following with the API key value supplied privately by the operator.
CREATE OR REPLACE SECRET ZINZU_LLM_API_KEY
    TYPE = GENERIC_STRING
    SECRET_STRING = '<YOUR_API_KEY>';

CREATE OR REPLACE EXTERNAL ACCESS INTEGRATION ZINZU_LLM_API_EAI
    ALLOWED_NETWORK_RULES = (ZINZU_LLM_API_NETWORK_RULE)
    ALLOWED_AUTHENTICATION_SECRETS = (ZINZU_LLM_API_KEY)
    ENABLED = TRUE;

-- Grant the integration to the role that owns/runs the Notebook.
GRANT USAGE ON INTEGRATION ZINZU_LLM_API_EAI TO ROLE <NOTEBOOK_ROLE>;

-- After the Notebook exists, bind EAI + Secret to it.
-- Replace <NOTEBOOK_NAME> with the actual notebook object name.
ALTER NOTEBOOK <NOTEBOOK_NAME>
    SET EXTERNAL_ACCESS_INTEGRATIONS = (ZINZU_LLM_API_EAI),
        SECRETS = ('openai_api_key' = ZINZU_POC.ANALYTICS.ZINZU_LLM_API_KEY);

-- Verify grants and integration state with SHOW / DESCRIBE commands as needed.
-- Notebook code reads the secret with:
--   import streamlit as st
--   api_key = st.secrets["openai_api_key"]
