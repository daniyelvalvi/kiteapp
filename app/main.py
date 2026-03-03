from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.backtest import run_backtest
from app.models import BacktestRequest

app = FastAPI(title="Strategy Lab")
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


@app.get("/", response_class=HTMLResponse)
def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.post("/api/backtest")
def backtest(payload: dict):
    params = BacktestRequest(**payload)
    return run_backtest(params)
