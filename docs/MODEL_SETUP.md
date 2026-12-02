# Hướng dẫn cài Model & llama.cpp

## 1. Vị trí trong thư mục cài

```
<Thư mục cài>\models\            # đặt file *.gguf
<Thư mục cài>\runtime\llama\     # llama-server.exe + DLL
<Thư mục cài>\Saves\             # save + backup (portable)
<Thư mục cài>\Config\            # launcher.json
```

Mặc định thư mục cài: `%LOCALAPPDATA%\ThienHaKieuHung\Game` (có thể chọn nơi khác khi cài).

## 2. Chọn bản llama.cpp theo GPU

- **NVIDIA** (có `nvidia-smi`): tải bản **CUDA 12** `llama-bXXXX-bin-win-cuda-x64.zip`.
- **AMD / Intel** (không có CUDA): tải bản **Vulkan** `llama-bXXXX-bin-win-vulkan-x64.zip`.
- **CPU only**: bản `llama-bXXXX-bin-win-llvm.zip` (installer đã bundle sẵn).
- Trang tải: https://github.com/ggml-org/llama.cpp/releases

Giải nén, copy `llama-server.exe` và các DLL vào `<Thư mục cài>\runtime\llama\`.

## 3. Tải model GGUF

- Qwen2.5-1.5B Q4_K_M (khuyến nghị):
  https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/resolve/main/qwen2.5-1.5b-instruct-q4_k_m.gguf
- Qwen2.5-3B Q4_K_M (tùy chọn):
  https://huggingface.co/Qwen/Qwen2.5-3B-Instruct-GGUF/resolve/main/qwen2.5-3b-instruct-q4_k_m.gguf

Đặt file vào `<Thư mục cài>\models\`.

## 4. Dùng launcher Setup

1. Mở launcher → **Setup**.
2. Xem GPU + link tải đúng bản.
3. Chọn thư mục `runtime\llama` (có `llama-server.exe`).
4. Chọn file `*.gguf`.
5. Launcher kiểm tra: GGUF magic `GGUF`, size > 100 MB; `llama-server --version` OK.
6. **Start** → health 8080 OK → AI bật.

## 5. Kiểm tra nhanh

- `runtime\llama\llama-server.exe --version` chạy được.
- File model có chữ `GGUF` ở 4 byte đầu.
- Launcher báo Runtime/AI xanh.

Nếu AI tắt, game vẫn chạy (fallback template).