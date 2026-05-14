"""nano-os web dashboard entry point."""
import uvicorn

if __name__ == "__main__":
    uvicorn.run("nano_os.app:app", host="0.0.0.0", port=7770, reload=True)
