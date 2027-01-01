-- Actual DDL from the deployed Lambda
CREATE EXTERNAL TABLE IF NOT EXISTS skillgraph_db.sg_pilot_v4
(kind string, item_id string, skill string)
PARTITIONED BY (batch string)
ROW FORMAT SERDE 'org.openx.data.jsonserde.JsonSerDe'
LOCATION 's3://skillgraph-lsda-2026/skillgraph_pilot_v4/facts/'
TBLPROPERTIES ('projection.enabled'='true','projection.batch.type'='injected',
'storage.location.template'='s3://skillgraph-lsda-2026/skillgraph_pilot_v4/facts/${batch}/');
