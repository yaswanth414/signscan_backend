# 🚀 Quick Reference Card

## **Start Using the AI Model in 30 Seconds**

### Web Interface (Easiest)
```bash
python manage.py runserver
# Visit: http://localhost:8000/
```

### Command Line (Fastest)
```bash
python predict.py --image traffic_sign.jpg
```

### API Call (For Code)
```bash
curl -X POST -F "image=@sign.jpg" http://localhost:8000/detect-sign/
```

---

## **All Commands**

| Task | Command |
|------|---------|
| **Train Model** | `python mannage.py train` |
| **Evaluate Model** | `python mannage.py evaluate` |
| **Single Image** | `python predict.py --image sign.jpg` |
| **Batch Process** | `python batch_predict.py --directory ./images --stats` |
| **View Prediction** | `python predict.py --image sign.jpg --visualize` |
| **Start Web Server** | `python manage.py runserver` |
| **Run Django Commands** | `python mannage.py runserver` |
| **Get Model Info** | `python mannage.py info` |

---

## **API Endpoints**

```
POST   /detect-sign/        → Predict image
GET    /api/model-info/     → Get model details
GET    /api/classes/        → List all signs
GET    /                    → Web upload interface
```

---

## **Model Stats**

- **Accuracy**: 81.97%
- **Classes**: 55 traffic signs
- **Speed**: Real-time predictions
- **Best Classes**: Stop (99%), Speed limits (99%), No entry (98%)

---

## **File Locations**

```
Key Model: yaswanth/detection/model/traffic_sign_classifier.keras
Training: yaswanth/train_classifier.py
Prediction: yaswanth/predict.py
Web UI: yaswanth/detection/templates/detection/index.html
Django API: yaswanth/detection/views.py
```

---

## **Troubleshooting**

| Issue | Solution |
|-------|----------|
| Port 8000 in use | `python manage.py runserver 8001` |
| Model not found | `python mannage.py train` |
| Template error | Check `APP_DIRS = True` in settings |
| Import error | `pip install tensorflow` |

---

## **Next Steps**

1. ✅ Start web server: `python manage.py runserver`
2. ✅ Upload traffic sign image
3. ✅ Get instant prediction with confidence
4. ✅ See improvement guide for 90%+ accuracy

---

**Built with**: TensorFlow, Django, Python  
**Model**: MobileNetV2 + Transfer Learning  
**Status**: ✅ Ready to Deploy
