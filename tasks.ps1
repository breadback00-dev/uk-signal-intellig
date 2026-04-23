param(
    [ValidateSet("install", "build", "test", "extract", "dashboard", "all")]
    [string]$Task = "all"
)

switch ($Task) {
    "install" {
        pip install -r requirements.txt
    }
    "build" {
        python -m pipeline.build
    }
    "test" {
        python -m unittest discover -s tests
    }
    "extract" {
        python -m pipeline.ingest_issue --issue ISSUE_001.md --out data/processed/issue_extraction.json
    }
    "dashboard" {
        streamlit run dashboard/app.py
    }
    "all" {
        pip install -r requirements.txt
        python -m pipeline.ingest_issue --issue ISSUE_001.md --out data/processed/issue_extraction.json
        python -m pipeline.build
        python -m unittest discover -s tests
    }
}
