from flask import Flask, render_template_string, request, send_file
from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
from PIL import Image, UnidentifiedImageError
import io, os

app = Flask(__name__)

# Simple HTML for upload
html = """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>Secure Image Encryption</title>
  <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
  <style>
    body {
      background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
      min-height: 100vh;
      display: flex;
      align-items: center;
      justify-content: center;
      font-family: 'Segoe UI', sans-serif;
    }
    .wrapper {
      width: 95%;
      max-width: 1100px;
    }
    .title {
      text-align: center;
      color: #fff;
      font-weight: 700;
      margin-bottom: 40px;
      text-shadow: 0px 4px 12px rgba(0,0,0,0.2);
    }
    .card {
      backdrop-filter: blur(15px);
      background: rgba(255, 255, 255, 0.15);
      border: 1px solid rgba(255, 255, 255, 0.3);
      border-radius: 20px;
      box-shadow: 0 8px 30px rgba(0,0,0,0.2);
      padding: 25px;
      transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    .card:hover {
      transform: translateY(-5px);
      box-shadow: 0 12px 40px rgba(0,0,0,0.3);
    }
    .card h4 {
      color: #fff;
      margin-bottom: 20px;
      font-weight: 600;
    }
    label {
      color: #f1f1f1;
    }
    .form-control {
      border-radius: 12px;
    }
    .btn {
      border-radius: 12px;
      padding: 12px;
      font-weight: 600;
      letter-spacing: 0.5px;
    }
    .btn-primary {
      background: #4facfe;
      border: none;
    }
    .btn-primary:hover {
      background: #00f2fe;
    }
    .btn-success {
      background: #43e97b;
      border: none;
    }
    .btn-success:hover {
      background: #38f9d7;
    }
    .preview {
      max-height: 220px;
      margin-top: 15px;
      border-radius: 15px;
      display: none;
      box-shadow: 0 4px 12px rgba(0,0,0,0.2);
    }
  </style>
</head>
<body>
  <div class="wrapper">
    <h1 class="title">🔒 Secure Image Encryption</h1>
    <div class="row g-4">
      <div class="col-md-6">
        <div class="card">
          <h4>Encrypt Image</h4>
          <form method="POST" action="/encrypt" enctype="multipart/form-data">
            <div class="mb-3">
              <label class="form-label">Upload Image</label>
              <input type="file" class="form-control" name="image" accept="image/*" onchange="previewImage(event, 'encryptPreview')" required>
              <img id="encryptPreview" class="preview img-fluid">
            </div>
            <div class="mb-3">
              <label class="form-label">Password</label>
              <input type="password" class="form-control" name="password" placeholder="Enter password" required>
            </div>
            <button type="submit" class="btn btn-primary w-100">Encrypt</button>
          </form>
        </div>
      </div>
      <div class="col-md-6">
        <div class="card">
          <h4>Decrypt Image</h4>
          <form method="POST" action="/decrypt" enctype="multipart/form-data">
            <div class="mb-3">
              <label class="form-label">Upload Encrypted File</label>
              <input type="file" class="form-control" name="file" accept=".bin" required>
            </div>
            <div class="mb-3">
              <label class="form-label">Password</label>
              <input type="password" class="form-control" name="password" placeholder="Enter password" required>
            </div>
            <button type="submit" class="btn btn-success w-100">Decrypt</button>
          </form>
        </div>
      </div>
    </div>
  </div>

<script>
function previewImage(event, previewId) {
    const file = event.target.files[0];
    if (file) {
        const reader = new FileReader();
        reader.onload = function(e) {
            const img = document.getElementById(previewId);
            img.src = e.target.result;
            img.style.display = 'block';
        }
        reader.readAsDataURL(file);
    }
}
</script>
</body>
</html>
"""



# Helper functions
def pad(data):
    while len(data) % 16 != 0:
        data += b' '
    return data

def encrypt_image(image_data, password):
    key = password.ljust(32, ' ')[:32].encode()
    cipher = AES.new(key, AES.MODE_ECB)
    return cipher.encrypt(pad(image_data))

def decrypt_image(encrypted_data, password):
    key = password.ljust(32, ' ')[:32].encode()
    cipher = AES.new(key, AES.MODE_ECB)
    return cipher.decrypt(encrypted_data).rstrip(b' ')

@app.route("/", methods=["GET"])
def index():
    return render_template_string(html)

@app.route("/encrypt", methods=["POST"])
def encrypt():
    image_file = request.files["image"]
    password = request.form["password"]

    img = Image.open(image_file)
    img_bytes = io.BytesIO()
    img.save(img_bytes, format="PNG")
    encrypted = encrypt_image(img_bytes.getvalue(), password)

    return send_file(io.BytesIO(encrypted), download_name="encrypted_image.bin", as_attachment=True)

@app.route("/decrypt", methods=["POST"])
def decrypt():
    enc_file = request.files["file"]
    password = request.form["password"]
    encrypted_data = enc_file.read()

    try:
        decrypted = decrypt_image(encrypted_data, password)
        img = Image.open(io.BytesIO(decrypted))
        img_bytes = io.BytesIO()
        img.save(img_bytes, format="PNG")
        return send_file(io.BytesIO(img_bytes.getvalue()), download_name="decrypted_image.png", as_attachment=True)
    except UnidentifiedImageError:
        return """
        <script>
            alert("Incorrect key or corrupted file!");
            window.location.href = "/";
        </script>
        """

if __name__ == "__main__":
    app.run(debug=True)