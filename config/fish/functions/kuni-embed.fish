function kuni-embed --description 'Запуск сервера эмбеддингов Qwen3 для Kuni на порту 8082'
    ~/llama.cpp/build/bin/llama-server \
                -m ~/models/Qwen3-Embedding-0.6B-Q8_0.gguf \
                --embedding \
                --pooling last \
                --host 127.0.0.1 \
                --port 8082 \
                -ngl 0 \
                -t 4 $argv
end
