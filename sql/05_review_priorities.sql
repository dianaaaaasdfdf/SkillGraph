-- Create review-priority classification on the current integrated view.
-- This is a prioritization of syllabus review, NOT proof that teaching is absent.
CREATE OR REPLACE VIEW skillgraph_db.sg_review_priorities AS
SELECT
    skill_name, jobs_mentioning_skill, demand_pct,
    documented_courses, coverage_status,
    CASE WHEN skill_name IN (
        'Python','SQL','Apache Spark','Databricks','AWS','Azure','dbt',
        'Airflow','Docker','Power BI','Tableau','Git','Snowflake','BigQuery',
        'Google Cloud','Kubernetes','PyTorch','TensorFlow','Terraform',
        'Kafka','Hadoop','PostgreSQL','Scala','Looker','R Programming'
    ) THEN 'SPECIFIC_TECHNOLOGY'
      ELSE 'BROADER_SKILL_OR_METHOD' END AS skill_category,
    CASE WHEN coverage_status = 'NEEDS_CURRICULUM_REVIEW'
      THEN demand_pct ELSE NULL END AS review_priority_pct
FROM skillgraph_db.sg_final_skill_comparison;

-- Run separately after view creation:
-- SELECT skill_name, jobs_mentioning_skill, demand_pct, documented_courses
-- FROM skillgraph_db.sg_review_priorities
-- WHERE skill_category = 'SPECIFIC_TECHNOLOGY'
-- AND coverage_status = 'NEEDS_CURRICULUM_REVIEW'
-- AND jobs_mentioning_skill > 0
-- ORDER BY demand_pct DESC LIMIT 15;
