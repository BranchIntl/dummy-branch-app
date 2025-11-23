from app import create_app

app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, ssl_context=("certs/branchloans.crt", "certs/branchloans.key"))
