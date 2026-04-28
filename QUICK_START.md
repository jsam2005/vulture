# Quick Start Guide - IDS Demonstration

## ✅ Setup Complete!

Your AI-Powered Intrusion Detection System is ready for demonstration.

## What's Been Done

1. ✅ **Python Dependencies Installed** - All required packages installed
2. ✅ **Demo Dataset Created** - `data/demo_dataset.csv` with 5,000 samples
3. ✅ **ML Models Trained** - All 4 models trained and saved:
   - Random Forest: 100% accuracy
   - XGBoost: 100% accuracy  
   - LSTM: 99% accuracy
   - SVM: 98.3% accuracy

## Dataset Information

- **Location**: `data/demo_dataset.csv`
- **Samples**: 5,000 total
- **Distribution**:
  - Normal: 3,000 (60%)
  - DoS: 1,000 (20%)
  - Probe: 500 (10%)
  - R2L: 350 (7%)
  - U2R: 150 (3%)
- **Features**: 13 features (protocol, packet_size, ports, flags, etc.)

## Running the Application

### Option 1: Start Backend Only (for API testing)

```bash
cd e:\internship\vulture
$env:PYTHONPATH="e:\internship\vulture"
uvicorn backend.main:app --reload
```

Then visit: http://localhost:8000/docs for API documentation

### Option 2: Full Setup (Backend + Frontend)

**Terminal 1 - Backend:**
```bash
cd e:\internship\vulture
$env:PYTHONPATH="e:\internship\vulture"
uvicorn backend.main:app --reload
```

**Terminal 2 - Frontend:**
```bash
cd e:\internship\vulture\frontend
npm install
npm start
```

Then visit: http://localhost:3000

**Default Login:**
- Username: `admin`
- Password: `admin123`

## Database

The system is configured to use SQLite (no setup required). The database file `ids.db` will be created automatically when you first run the application.

## Testing the Models

You can test the classification directly:

```python
from ml_engine.classification.real_time_classifier import RealTimeClassifier
from ml_engine.preprocessing.feature_extractor import FeatureExtractor
import numpy as np

# Load classifier
classifier = RealTimeClassifier(model_name='random_forest')

# Create sample features (13 features)
sample_features = np.array([
    6,      # protocol (TCP)
    500,    # packet_size
    12345,  # src_port
    80,     # dst_port
    12265,  # port_diff
    2,      # tcp_flags (SYN)
    8192,   # tcp_window
    64,     # ttl
    0.1,    # time_since_last
    450,    # avg_packet_size
    50,     # std_packet_size
    123,    # src_ip_hash
    456     # dst_ip_hash
])

# Classify
result = classifier.classify(sample_features, source_ip="192.168.1.100", destination_ip="10.0.0.1")
print(result)
```

## Files Created

- `data/demo_dataset.csv` - Demonstration dataset
- `ml_engine/models/random_forest.pkl` - Trained Random Forest model
- `ml_engine/models/xgboost.pkl` - Trained XGBoost model
- `ml_engine/models/svm.pkl` - Trained SVM model
- `ml_engine/models/lstm.h5` - Trained LSTM model
- `ml_engine/models/preprocessor.pkl` - Feature preprocessor

## Next Steps

1. **Start the backend server** to test the API
2. **Install frontend dependencies** if you want the web dashboard
3. **Test packet capture** (requires admin privileges and network interface access)
4. **Demonstrate threat detection** using the trained models

## Notes for Demonstration

- The dataset is synthetic and designed for demonstration purposes
- Models show high accuracy because the dataset has clear patterns
- For production, use real datasets like NSL-KDD or CICIDS2017
- Packet capture requires appropriate network permissions

## Troubleshooting

**If models aren't found:**
- Check `ml_engine/models/` directory exists
- Re-run: `python ml_engine/training/train_models.py`

**If database errors:**
- The system uses SQLite by default (no setup needed)
- Database file `ids.db` will be created automatically

**If import errors:**
- Set PYTHONPATH: `$env:PYTHONPATH="e:\internship\vulture"`
- Or run from project root directory

---

**Your IDS system is ready for demonstration! 🎉**

