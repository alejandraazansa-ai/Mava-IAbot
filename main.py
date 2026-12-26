import uvicorn
from settings import HOST, PORT
from logger import get_logger

log = get_logger("main")

if __name__ == "__main__":
    log.info("Iniciando servidor en http://%s:%s", HOST, PORT)
    uvicorn.run("server:app", host=HOST, port=PORT, reload=False)
  
