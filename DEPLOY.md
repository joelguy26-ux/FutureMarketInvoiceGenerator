# 🚀 Deployment Guide

Complete guide to deploy your Invoice Generator web app to production.

---

## 🎯 Quick Deploy Options

### Option 1: Render (Easiest - Recommended)

1. **Sign up at [render.com](https://render.com)** (free tier available)

2. **Create New Web Service**

3. **Connect your GitHub repository** or upload files

4. **Configure:**
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `python app.py`
   - Environment: Python 3

5. **Deploy!** Your app will be live at `your-app.onrender.com`

**Render automatically:**
- Provides free SSL
- Handles auto-scaling
- Free tier: 750 hours/month

---

### Option 2: Heroku

1. **Install Heroku CLI**

2. **Create `Procfile`** in root directory:
```
web: python app.py
```

3. **Deploy:**
```bash
heroku create your-app-name
git push heroku main
heroku open
```

4. **Set up environment variables:**
```bash
heroku config:set FLASK_ENV=production
heroku config:set SECRET_KEY=your-random-secret-key
```

**Note:** Heroku free tier discontinued, paid plans available.

---

### Option 3: Railway

1. **Sign up at [railway.app](https://railway.app)**

2. **New Project** → Deploy from GitHub

3. **Settings:**
   - Start Command: `python app.py`
   - Python version: 3.9+

4. **Deploy!**

**Railway offers:**
- $5/month free credit
- Automatic deployments
- HTTPS included

---

### Option 4: PythonAnywhere

1. **Sign up at [pythonanywhere.com](https://pythonanywhere.com)**

2. **Upload files** via Files tab

3. **Create Web App:**
   - Manual configuration
   - Python 3.9
   - WSGI file: `/home/username/yourapp/app.py`

4. **Reload web app**

**PythonAnywhere:**
- Free tier available
- Beginner-friendly
- Direct file editing

---

### Option 5: DigitalOcean App Platform

1. **Create new app** on DigitalOcean

2. **Connect GitHub**

3. **Configure:**
   - Build Command: `pip install -r requirements.txt`
   - Run Command: `python app.py`
   - HTTP Port: `5000`

4. **Deploy!**

**DigitalOcean:**
- $5/month starter plan
- Great performance
- Auto-scaling

---

## 🔧 Production Configuration

### Before Deploying

1. **Update secret key** in `app.py`:
```python
import os
app.secret_key = os.environ.get('SECRET_KEY', 'your-production-secret-key-change-this')
```

2. **Disable debug mode:**
```python
app.run(debug=False, host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))
```

3. **Set environment variables:**
```bash
export SECRET_KEY="your-super-secret-key-here"
export FLASK_ENV="production"
```

4. **For production servers, use gunicorn:**
```bash
pip install gunicorn
```

Update startup command to:
```bash
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

---

## 📋 Environment Variables

Set these in your hosting platform:

| Variable | Description | Example |
|----------|-------------|---------|
| `SECRET_KEY` | Flask secret key | Random string |
| `PORT` | Server port | 5000 |
| `FLASK_ENV` | Environment | production |

---

## 🌐 Custom Domain Setup

### Render/Railway/DigitalOcean

1. Add custom domain in platform settings
2. Update DNS records
3. SSL auto-configured

### PythonAnywhere

1. Go to Web tab
2. Add domain
3. Configure DNS A/CNAME records
4. SSL certificate available

---

## 🔒 Security Checklist

- [ ] Changed default secret key
- [ ] Debug mode disabled
- [ ] HTTPS enabled
- [ ] Environment variables set
- [ ] Static files served properly
- [ ] Error pages configured
- [ ] Rate limiting added (optional)
- [ ] CORS configured (optional)

---

## 📊 Monitoring

### Add Logging

In `app.py`, add:
```python
import logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
```

### Analytics

Consider adding:
- Google Analytics
- Mixpanel
- Plausible Analytics

---

## 🚀 Post-Deployment

1. **Test all features:**
   - Landing page loads
   - Invoice form works
   - PDF generation succeeds
   - Downloads work

2. **Check mobile responsiveness**

3. **Test on different browsers**

4. **Monitor for errors**

5. **Set up backups** (database if added later)

---

## 💰 Cost Comparison

| Platform | Free Tier | Paid Plans | Best For |
|----------|-----------|------------|----------|
| Render | 750 hrs/mo | $7+/month | Beginner-friendly |
| Railway | $5 credit | $5+/month | Modern deployment |
| PythonAnywhere | Yes | $5+/month | Learning |
| Heroku | No longer free | $7+/month | Established apps |
| DigitalOcean | No | $5+/month | Full control |

---

## 🆘 Troubleshooting

### App Won't Start

- Check Python version (3.7+ required)
- Verify all dependencies installed
- Check for port conflicts
- Review application logs

### PDF Generation Fails

- Ensure reportlab installed
- Check write permissions for temp directory
- Verify form data submission

### Static Files Not Loading

- Check `static` folder structure
- Verify Flask static URL configuration
- Clear browser cache

---

## 📞 Support Resources

- [Flask Documentation](https://flask.palletsprojects.com/)
- [Render Docs](https://render.com/docs)
- [Railway Docs](https://docs.railway.app)
- [PythonAnywhere Help](https://help.pythonanywhere.com/)

---

## ✨ Next Steps

After deployment:
1. Share your URL!
2. Monitor usage
3. Gather feedback
4. Iterate and improve
5. Consider adding features

---

**Your invoice generator is ready for the world! 🌍**

