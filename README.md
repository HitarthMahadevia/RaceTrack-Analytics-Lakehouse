<<<<<<< HEAD
# 🏎️ RaceTrack Analytics Lakehouse

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org/)
[![PySpark](https://img.shields.io/badge/PySpark-3.4+-orange.svg)](https://spark.apache.org/)
[![dbt](https://img.shields.io/badge/dbt-1.7+-red.svg)](https://www.getdbt.com/)
[![MLflow](https://img.shields.io/badge/MLflow-2.9+-green.svg)](https://mlflow.org/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> A modern, production-grade data platform for Formula 1 racing analytics powered by Azure Databricks, dbt, Great Expectations, and MLflow.

---

## 📊 Project Overview

**RaceTrack Analytics Lakehouse** is an end-to-end data engineering and machine learning platform that processes Formula 1 racing data from the Ergast API. The project demonstrates modern data engineering practices including automated data quality validation, SQL-based transformations with dbt, and machine learning pipelines with MLflow.

### Key Features

✅ **Data Quality Engineering** - 43 automated validation rules with Great Expectations  
✅ **Modern Transformations** - 12 dbt SQL models with complete data lineage  
✅ **ML Pipeline** - Race prediction models with MLflow experiment tracking  
✅ **Medallion Architecture** - Bronze → Silver → Gold data layers  
✅ **Production-Ready** - Comprehensive testing, documentation, and best practices  

---

## 🏗️ Architecture

![Architecture Diagram](Architecture%20diagram.png)

### Data Flow

```
Ergast API → Bronze Layer (Raw) → Data Quality Checks → Silver Layer (Processed) 
→ dbt Transformations → Gold Layer (Analytics) → ML Pipeline → Predictions
```

### Components

| Layer | Technology | Purpose |
|-------|------------|---------|
| **Ingestion** | PySpark | Extract data from Ergast API, apply schemas, load to Bronze |
| **Data Quality** | Great Expectations | Validate data integrity with 43 automated rules |
| **Transformation** | dbt Core | Transform data with SQL, generate lineage, run tests |
| **ML Pipeline** | MLflow | Feature engineering, model training, experiment tracking |
| **Storage** | Azure Data Lake | Parquet format across Bronze/Silver/Gold layers |
| **Compute** | Azure Databricks | Unified analytics platform |

---

## 📁 Project Structure

```
RaceTrack-Analytics-Lakehouse/
│
├── ingestion/                          # Data ingestion layer
│   └── notebooks/                      # 8 PySpark ingestion notebooks
│       ├── 1.ingest_circuits_file.py
│       ├── 2.ingest_races.csv_file.py
│       ├── 3.ingest_constructors_file.py
│       ├── 4.ingest_driver_file.py
│       ├── 5.ingest_results.json_file.py
│       ├── 6.ingest_pit_stops.json_file.py
│       ├── 7.ingest_lap_times_file.py
│       └── 8.ingest_qualifying_file.py
│
├── transformation/                     # Legacy PySpark transformations
│   └── notebooks/                      # Original transformation notebooks
│
├── dbt_transform/                      # Modern dbt transformations
│   ├── models/
│   │   ├── staging/                    # 5 staging models
│   │   │   ├── stg_circuits.sql
│   │   │   ├── stg_races.sql
│   │   │   ├── stg_drivers.sql
│   │   │   ├── stg_constructors.sql
│   │   │   └── stg_results.sql
│   │   ├── intermediate/               # 2 intermediate models
│   │   │   ├── int_race_circuits.sql
│   │   │   └── int_driver_constructor.sql
│   │   └── marts/                      # 5 analytics marts
│   │       ├── race_results.sql
│   │       ├── driver_standings.sql
│   │       ├── constructor_standings.sql
│   │       ├── dominant_drivers.sql
│   │       └── dominant_teams.sql
│   ├── tests/                          # Custom dbt tests
│   ├── macros/                         # Reusable SQL functions
│   ├── dbt_project.yml                 # dbt configuration
│   └── profiles.yml                    # Connection profiles
│
├── data_quality/                       # Data quality framework
│   ├── great_expectations/
│   │   ├── great_expectations.yml      # GE configuration
│   │   ├── circuits_suite.json         # 11 validation rules
│   │   ├── races_suite.json            # 9 validation rules
│   │   ├── drivers_suite.json          # 8 validation rules
│   │   ├── constructors_suite.json     # 6 validation rules
│   │   └── results_suite.json          # 9 validation rules
│   └── notebooks/
│       ├── 01_setup_great_expectations.py
│       └── 02_run_validations.py
│
├── ml_pipeline/                        # Machine learning pipeline
│   ├── notebooks/
│   │   ├── 01_exploratory_analysis.py
│   │   ├── 02_feature_engineering.py
│   │   ├── 03_model_training.py
│   │   └── 04_model_deployment.py
│   ├── src/
│   │   ├── features/                   # Feature engineering modules
│   │   │   ├── driver_features.py
│   │   │   ├── team_features.py
│   │   │   └── circuit_features.py
│   │   ├── models/                     # Model training classes
│   │   │   ├── random_forest_model.py
│   │   │   └── xgboost_model.py
│   │   └── utils/                      # Utility functions
│   │       ├── data_loader.py
│   │       └── evaluation_metrics.py
│   └── config/                         # ML configuration
│       ├── training_config.yaml
│       └── model_config.yaml
│
├── includes/                           # Shared utilities
│   ├── configuration.py                # Path configurations
│   └── common_functions.py             # Helper functions
│
├── tests/                              # Test suites
│   ├── unit/
│   └── integration/
│
├── Architecture diagram.png            # Architecture visualization
├── README.md                           # This file
├── requirements.txt                    # Python dependencies
└── .gitignore                          # Git ignore rules
```

---

## 🛠️ Technology Stack

### Core Technologies
- **Cloud Platform:** Azure (Databricks, Data Lake Storage Gen2)
- **Data Processing:** Apache Spark, PySpark
- **Transformations:** dbt Core
- **Data Quality:** Great Expectations
- **ML/AI:** MLflow, scikit-learn, XGBoost
- **Languages:** Python, SQL

### Key Libraries
```
pyspark==3.4.0
dbt-core==1.7.0
dbt-databricks==1.7.0
great-expectations==0.18.0
mlflow==2.9.0
scikit-learn==1.3.0
xgboost==2.0.0
pandas==2.0.0
numpy==1.24.0
```

---

## 📊 Data Sources

Data is sourced from the **Ergast Developer API** (http://ergast.com/mrd/), covering Formula 1 racing from 1950 to present.

### Datasets (8 sources)
1. **Circuits** - Race track information (name, location, coordinates)
2. **Races** - Race details (date, location, year, round)
3. **Drivers** - Driver profiles (name, nationality, DOB)
4. **Constructors** - Team/manufacturer data
5. **Results** - Race finishing positions and points
6. **Pit Stops** - Pit stop timing data
7. **Lap Times** - Individual lap performance
8. **Qualifying** - Qualifying session results

---

## ⚙️ Implementation Details

### 1. Data Ingestion (PySpark)

**8 ingestion notebooks** that:
- Extract data from Ergast API
- Apply schema validation
- Handle incremental loading for large datasets
- Add audit columns (ingestion_date, data_source)
- Store in Parquet format

**Key Features:**
- Schema enforcement with StructType
- Column standardization and renaming
- Error handling and logging
- Supports both full and incremental loads

### 2. Data Quality (Great Expectations)

**43 automated validation rules** across 5 datasets:

| Dataset | Rules | Validations |
|---------|-------|-------------|
| Circuits | 11 | Uniqueness, nulls, coordinate ranges |
| Races | 9 | Year validation, referential integrity |
| Drivers | 8 | Format validation, uniqueness |
| Constructors | 6 | Basic integrity checks |
| Results | 9 | Range validation, relationships |

**Features:**
- Pre and post-ingestion validation
- Automated quality reports
- Data profiling and statistics
- Configurable expectation suites

### 3. Transformations (dbt)

**12 SQL models** organized in 3 layers:

**Staging Layer (5 models):**
- Clean and standardize raw data
- Apply data quality filters
- Create base views for downstream processing

**Intermediate Layer (2 models):**
- Join related datasets
- Implement business logic
- Create reusable data structures

**Marts Layer (5 models):**
- Race results (comprehensive results with all context)
- Driver standings (championship points and rankings)
- Constructor standings (team championship rankings)
- Dominant drivers (all-time driver analysis)
- Dominant teams (all-time team analysis)

**Testing:**
- 20+ automated dbt tests
- Unique and not-null constraints
- Referential integrity checks
- Custom business logic tests

### 4. Machine Learning Pipeline (MLflow)

**Feature Engineering:**
- 8 predictive features from historical data
- Driver statistics (win rate, podium rate, recent form)
- Team performance metrics
- Circuit characteristics

**Model Training:**
- Logistic Regression (baseline)
- Random Forest (ensemble)
- XGBoost (gradient boosting)

**MLflow Integration:**
- Experiment tracking and comparison
- Parameter and metric logging
- Model registry and versioning
- Feature importance analysis

---

## 🚀 Getting Started

### Prerequisites
- Python 3.9+
- Azure account (free tier available)
- Databricks workspace (Community Edition works)
- Git

### Installation

1. **Clone the repository:**
```bash
git clone https://github.com/HitarthMahadevia/RaceTrack-Analytics-Lakehouse.git
cd RaceTrack-Analytics-Lakehouse
```

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

3. **Configure Azure connection:**
   - Update `includes/configuration.py` with your storage paths
   - Set up Databricks cluster with required libraries

4. **Run the pipeline:**
   - Upload notebooks to Databricks workspace
   - Execute ingestion → transformation → ML pipeline

---

## 📈 Key Highlights

### Data Engineering
✅ Medallion architecture (Bronze → Silver → Gold)  
✅ Incremental data loading for large datasets  
✅ Schema enforcement and validation  
✅ Automated data quality checks  
✅ Audit columns and data lineage  

### Analytics Engineering
✅ SQL-based transformations with dbt  
✅ Modular, reusable data models  
✅ Automated testing framework  
✅ Data lineage visualization  
✅ Auto-generated documentation  

### ML Engineering
✅ End-to-end ML pipeline  
✅ Feature engineering from historical data  
✅ Multiple model comparison  
✅ Experiment tracking with MLflow  
✅ Model registry and versioning  

---

## 🎓 Skills Demonstrated

This project showcases expertise in:

- **Data Engineering:** ETL/ELT pipelines, data lake architecture, incremental loading
- **Analytics Engineering:** dbt modeling, SQL optimization, data transformation
- **Data Quality Engineering:** Validation frameworks, automated testing, data profiling
- **Machine Learning Engineering:** Feature engineering, model training, MLOps
- **Cloud Engineering:** Azure services, Databricks, distributed computing
- **Software Engineering:** Code organization, version control, documentation

---

## 📊 Project Metrics

- **Total Files:** 64 files
- **Lines of Code:** 3,000+ lines
- **Data Sources:** 8 datasets
- **Ingestion Notebooks:** 8 notebooks
- **dbt Models:** 12 SQL models
- **Data Quality Rules:** 43 validation rules
- **ML Models:** 3 model types
- **Automated Tests:** 20+ tests

---

## 🔮 Future Enhancements

- [ ] Add CI/CD pipeline with GitHub Actions
- [ ] Implement real-time streaming with Azure Event Hubs
- [ ] Add weather data for improved predictions
- [ ] Create interactive Power BI dashboards
- [ ] Implement data drift monitoring
- [ ] Add model retraining automation
- [ ] Deploy prediction API endpoint
- [ ] Add comprehensive unit tests
- [ ] Implement incremental dbt models
- [ ] Add more ML models (Neural Networks, LightGBM)

---

## 🤝 Contributing

Contributions, issues, and feature requests are welcome! Feel free to check the [issues page](../../issues).

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- **Ergast Developer API** for providing comprehensive F1 data
- **Azure Databricks** for the powerful unified analytics platform
- **dbt Labs** for the modern transformation framework
- **Great Expectations** for data quality tools
- **MLflow** for ML lifecycle management

---

## 📧 Contact

**HITARTH MAHADEVIA** - [@Mahadevia Hitarth Hiten](https://linkedin.com/in/hitarth-mahadevia)

---

## ⭐ Show Your Support

If you find this project helpful, please consider giving it a star! ⭐

---

**Built with ❤️ for Formula 1 and Data Engineering**
=======
# RaceTrack-Analytics-Lakehouse
Modern F1 data platform with dbt, Great Expectations, and MLflow
>>>>>>> 6e666ff7fff045116b94d4f3f5b278439eaa2c42
