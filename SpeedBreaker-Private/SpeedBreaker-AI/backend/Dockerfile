FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 HOME=/home/user OMP_NUM_THREADS=2
RUN useradd -m -u 1000 user
WORKDIR /home/user/app
COPY requirements.txt .
RUN --mount=type=secret,id=ca if [ -f /run/secrets/ca ]; then export PIP_CERT=/run/secrets/ca; fi; pip install --no-cache-dir -r requirements.txt
COPY --chown=user:user app app
USER user
EXPOSE 7860
HEALTHCHECK --start-period=30s CMD python -c "import urllib.request,json,sys;sys.exit(not json.load(urllib.request.urlopen('http://127.0.0.1:7860/health'))['ready'])"
CMD ["uvicorn","app.main:app","--host","0.0.0.0","--port","7860","--workers","1"]
