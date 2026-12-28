from fastapi import FastAPI

app = FastAPI(title="Algolotl API")


@app.get("/healthz")
def headlthz():
    return {"status": "ok"}
