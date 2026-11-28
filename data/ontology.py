"""Skill ontology. Owned by P1.

Rankers may use aliases, parent and family. Only data/gen.py may use hidden_aliases.
"""


def _skill(family, parent, aliases, hidden_aliases):
    return {"aliases": aliases, "hidden_aliases": hidden_aliases, "parent": parent, "family": family}


SKILLS = {
    # backend
    "python": _skill("backend", "python_web", ["python", "python3"], ["django", "fastapi"]),
    "postgresql": _skill("backend", "databases", ["postgresql", "postgres"], ["psql", "pl/pgsql"]),
    "java": _skill("backend", "jvm", ["java"], ["spring boot", "jvm services"]),
    "golang": _skill("backend", "compiled_languages", ["golang", "go lang"], ["goroutines", "gin framework"]),
    "rest_api": _skill("backend", "api_design", ["rest api", "restful"], ["http endpoints", "openapi"]),
    "graphql": _skill("backend", "api_design", ["graphql", "gql"], ["apollo server", "hasura"]),
    "redis": _skill("backend", "databases", ["redis"], ["elasticache", "in-memory caching"]),
    "kafka": _skill("backend", "messaging", ["kafka", "apache kafka"], ["confluent", "event streaming"]),
    # data
    "spark": _skill("data", "big_data", ["spark", "pyspark"], ["databricks", "structured streaming"]),
    "hadoop": _skill("data", "big_data", ["hadoop", "hdfs"], ["mapreduce", "yarn clusters"]),
    "sql": _skill("data", "query_languages", ["sql", "structured query language"],
                  ["window functions", "stored procedures"]),
    "airflow": _skill("data", "orchestration", ["airflow", "apache airflow"], ["dag scheduling", "cloud composer"]),
    "snowflake": _skill("data", "warehousing", ["snowflake", "snowflake warehouse"], ["snowpipe", "snowpark"]),
    "dbt": _skill("data", "warehousing", ["dbt", "data build tool"], ["jinja models", "analytics engineering models"]),
    "pandas": _skill("data", "dataframes", ["pandas"], ["dataframes", "dataframe wrangling"]),
    "tableau": _skill("data", "business_intelligence", ["tableau"], ["lod expressions", "viz dashboards"]),
    # devops
    "docker": _skill("devops", "containers", ["docker", "dockerfile"], ["containerization", "oci images"]),
    "kubernetes": _skill("devops", "containers", ["k8s", "kubernetes"], ["eks", "container orchestration"]),
    "aws": _skill("devops", "cloud", ["aws", "amazon web services"], ["ec2", "s3 buckets"]),
    "terraform": _skill("devops", "infrastructure_as_code", ["terraform", "hcl"],
                        ["infrastructure as code", "tf modules"]),
    "ci_cd": _skill("devops", "delivery", ["ci/cd", "cicd"], ["jenkins pipelines", "github actions"]),
    "linux": _skill("devops", "systems", ["linux", "unix"], ["ubuntu", "bash scripting"]),
    "prometheus": _skill("devops", "observability", ["prometheus", "promql"], ["grafana alerting", "alertmanager"]),
    "git": _skill("devops", "version_control", ["git", "version control"], ["gitflow", "pull request workflows"]),
    # frontend
    "react": _skill("frontend", "ui_frameworks", ["react", "reactjs"], ["next.js", "jsx"]),
    "vue": _skill("frontend", "ui_frameworks", ["vue", "vue.js"], ["nuxt", "pinia"]),
    "typescript": _skill("frontend", "typed_javascript", ["typescript", "ts"], ["tsx", "angular"]),
    "javascript": _skill("frontend", "web_languages", ["javascript", "es6"], ["ecmascript", "vanilla js"]),
    "css": _skill("frontend", "markup_styling", ["css", "css3"], ["sass", "flexbox layouts"]),
    "html": _skill("frontend", "markup_styling", ["html", "html5"], ["semantic markup", "web accessibility"]),
    "redux": _skill("frontend", "state_management", ["redux", "redux toolkit"], ["rtk query", "flux state stores"]),
    "webpack": _skill("frontend", "build_tools", ["webpack"], ["module bundling", "code splitting"]),
    # ml
    "pytorch": _skill("ml", "deep_learning", ["pytorch", "torch"], ["torchvision", "lightning"]),
    "tensorflow": _skill("ml", "deep_learning", ["tensorflow", "keras"], ["tfx", "tensorboard"]),
    "scikit_learn": _skill("ml", "classical_ml", ["scikit-learn", "sklearn"], ["random forests", "gradient boosting"]),
    "nlp": _skill("ml", "applied_ml", ["nlp", "natural language processing"],
                  ["text classification", "named entity recognition"]),
    "computer_vision": _skill("ml", "applied_ml", ["computer vision", "opencv"],
                              ["object detection", "image segmentation"]),
    "llm": _skill("ml", "applied_ml", ["llm", "large language models"],
                  ["prompt engineering", "retrieval augmented generation"]),
    "mlops": _skill("ml", "ml_operations", ["mlops", "ml ops"], ["mlflow", "model registry"]),
    "statistics": _skill("ml", "ml_foundations", ["statistics", "statistical modeling"],
                         ["hypothesis testing", "a/b testing"]),
}
