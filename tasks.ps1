param(
    [ValidateSet("install", "build", "test", "dashboard", "all")]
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
    "dashboard" {
        streamlit run dashboard/app.py
    }
    "all" {
        pip install -r requirements.txt
        python -m pipeline.build
        python -m unittest discover -s tests
    }
}
