# AI-Powered Intrusion Detection System - Project Documentation

## Executive Summary

This project implements a comprehensive Intrusion Detection System (IDS) that uses machine learning to detect and classify network-based cyber threats in real-time. The system captures network traffic, extracts features, classifies packets using multiple ML models, and provides alerts through a web-based dashboard.

## Architecture Overview

### System Components

1. **Packet Capture Module** (`packet_capture/`)
   - Real-time network traffic capture using Scapy
   - Packet parsing and basic information extraction
   - Integration with feature extraction pipeline

2. **Feature Extraction** (`ml_engine/preprocessing/`)
   - Extracts 13+ features from network packets
   - Handles temporal features (time between packets)
   - Statistical features from packet history
   - Converts packets to ML-compatible format

3. **ML Classification Engine** (`ml_engine/classification/`)
   - Real-time packet classification
   - Supports multiple models (Random Forest, SVM, XGBoost, LSTM)
   - Confidence scoring and threat severity assessment
   - Automatic threat record creation

4. **Backend API** (`backend/`)
   - FastAPI-based RESTful API
   - Authentication with JWT
   - Database models and ORM
   - Real-time packet processing endpoints
   - Alert management

5. **Frontend Dashboard** (`frontend/`)
   - React.js-based web interface
   - Real-time threat visualization
   - Packet monitoring and search
   - Alert management interface

6. **Alert System** (`backend/services/alert_service.py`)
   - Email notifications
   - Web-based alerts
   - Alert logging and tracking

## Technical Stack

### Backend
- **Framework**: FastAPI 0.104+
- **Database**: PostgreSQL 15+ (SQLAlchemy ORM)
- **Authentication**: JWT (python-jose)
- **Packet Capture**: Scapy 2.5+

### Machine Learning
- **Libraries**: Scikit-learn, TensorFlow, XGBoost
- **Models**: Random Forest, SVM, XGBoost, LSTM
- **Preprocessing**: StandardScaler, LabelEncoder

### Frontend
- **Framework**: React.js 18+
- **Charts**: Recharts
- **HTTP Client**: Axios

### Deployment
- **Containerization**: Docker & Docker Compose
- **Web Server**: Uvicorn (ASGI)

## Data Flow

```
Network Traffic
    ↓
Packet Capture (Scapy)
    ↓
Feature Extraction
    ↓
ML Classification
    ↓
Threat Detection?
    ├─ Yes → Create Threat Record → Send Alerts → Dashboard
    └─ No → Log Packet → Continue Monitoring
```

## Feature Set

The system extracts the following features from network packets:

1. Protocol (TCP/UDP/ICMP numeric)
2. Packet size
3. Source port
4. Destination port
5. Port difference
6. TCP flags (numeric)
7. TCP window size
8. TTL
9. Time since last packet
10. Average packet size (from history)
11. Standard deviation of packet size
12. Source IP hash
13. Destination IP hash

## Attack Types Detected

1. **DoS (Denial of Service)**: High packet rate, small packets
2. **Probe**: Scanning activities, many connections to different ports
3. **R2L (Remote to Local)**: Unauthorized access attempts
4. **U2R (User to Root)**: Privilege escalation attempts
5. **Normal**: Legitimate traffic

## Alert Severity Levels

- **Low**: Low confidence detections
- **Medium**: Medium confidence, common attacks
- **High**: High confidence DoS or significant threats
- **Critical**: High confidence R2L/U2R attacks

## API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login and get token
- `GET /api/auth/me` - Get current user info

### Packets
- `GET /api/packets/` - List packets
- `GET /api/packets/stats` - Packet statistics
- `POST /api/packets/start-capture` - Start packet capture
- `POST /api/packets/stop-capture` - Stop packet capture
- `GET /api/packets/search` - Search packets with filters

### Alerts
- `GET /api/alerts/` - List alerts
- `GET /api/alerts/threats` - List detected threats
- `POST /api/alerts/threats/{id}/acknowledge` - Acknowledge threat
- `GET /api/alerts/stats` - Alert statistics

### Dashboard
- `GET /api/dashboard/stats` - Comprehensive dashboard statistics

## Database Schema

### Tables

1. **packets**: Raw packet data
2. **threats**: Detected threats with classification results
3. **alerts**: Alert notifications (email/web)
4. **users**: User accounts for authentication

## Performance Metrics

- **Latency**: < 5 seconds per packet (requirement met)
- **Throughput**: Supports 10K+ packets/hour
- **Model Accuracy**: Varies by model (typically 85-95% on test data)
- **Real-time Processing**: Yes, with background threading

## Security Considerations

1. **Authentication**: JWT-based with password hashing (bcrypt)
2. **Database**: Parameterized queries (SQLAlchemy ORM)
3. **API**: CORS protection, token-based auth
4. **Sensitive Data**: Environment variables for secrets
5. **Network Access**: Requires admin/root for packet capture

## Limitations & Future Improvements

### Current Limitations
1. Sample dataset used if real dataset not available
2. Simplified IP address handling (hash-based)
3. Basic feature set (can be expanded)
4. Single-threaded packet processing (can be parallelized)

### Future Enhancements
1. Support for more attack types
2. Deep learning models (CNN, RNN variants)
3. Distributed processing for high-volume traffic
4. Integration with SIEM systems
5. Automated response actions
6. Advanced visualization and analytics
7. Support for encrypted traffic analysis
8. Behavioral analysis and anomaly detection

## Testing

### Unit Tests
- Feature extraction tests
- Classification accuracy tests
- API endpoint tests

### Integration Tests
- End-to-end packet capture → classification → alert flow
- Database operations
- Authentication flow

### Performance Tests
- Throughput testing
- Latency measurements
- Model inference speed

## Deployment

### Development
```bash
# Backend
uvicorn backend.main:app --reload

# Frontend
cd frontend && npm start
```

### Production
```bash
# Using Docker
docker-compose up -d

# Or manual deployment
# 1. Set up production database
# 2. Configure environment variables
# 3. Run migrations
# 4. Deploy with gunicorn/uvicorn
# 5. Serve frontend with nginx
```

## Maintenance

### Regular Tasks
1. Monitor model performance and retrain if needed
2. Review and acknowledge alerts
3. Update dependencies
4. Backup database
5. Review logs for errors

### Model Retraining
- Retrain when new attack patterns emerge
- Use updated datasets
- Validate on test set before deployment

## Troubleshooting

### Common Issues

1. **Packet capture fails**
   - Check permissions (admin/root)
   - Verify network interface name
   - Install Npcap/WinPcap (Windows)

2. **Database connection errors**
   - Verify PostgreSQL is running
   - Check connection string in .env
   - Ensure database exists

3. **ML model not found**
   - Train models: `python ml_engine/training/train_models.py`
   - Check model files in `ml_engine/models/`

4. **Email alerts not sending**
   - Verify SMTP settings in .env
   - Use App Password for Gmail
   - Check firewall settings

## References

- NSL-KDD Dataset: https://www.unb.ca/cic/datasets/nsl.html
- CICIDS2017 Dataset: https://www.unb.ca/cic/datasets/ids-2017.html
- Scapy Documentation: https://scapy.readthedocs.io/
- FastAPI Documentation: https://fastapi.tiangolo.com/

## License

MIT License - See LICENSE file for details

## Contact & Support

For issues, questions, or contributions, please refer to the project repository.

