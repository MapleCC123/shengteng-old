from flask import Flask, Response
from flask_cors import CORS
import pyaudio

app = Flask(__name__)
CORS(app)  # 启用CORS，允许所有跨域请求

# 音频参数
CHUNK = 1024
FORMAT = pyaudio.paInt16
CHANNELS = 1
RATE = 44100


def generate_audio():
    p = pyaudio.PyAudio()
    stream = p.open(format=FORMAT,
                    channels=CHANNELS,
                    rate=RATE,
                    input=True,
                    frames_per_buffer=CHUNK)

    try:
        while True:
            data = stream.read(CHUNK)
            yield data
    finally:
        stream.stop_stream()
        stream.close()
        p.terminate()


@app.route('/')
def index():
    return '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>实时音频流</title>
        <script>
            window.onload = function() {
                const audioContext = new (window.AudioContext || window.webkitAudioContext)();
                const sampleRate = 44100;
                const channels = 1;

                fetch('/audio')
                    .then(response => {
                        if (!response.ok) {
                            throw new Error('Network response was not ok');
                        }
                        return response.body;
                    })
                    .then(body => {
                        const reader = body.getReader();
                        let buffer = new Uint8Array();

                        function processChunk({ done, value }) {
                            if (done) {
                                console.log('Stream complete');
                                return;
                            }

                            // 合并新数据
                            const newBuffer = new Uint8Array(buffer.length + value.length);
                            newBuffer.set(buffer, 0);
                            newBuffer.set(value, buffer.length);
                            buffer = newBuffer;

                            // 处理音频数据
                            if (buffer.length >= 4096) { // 至少处理4096字节
                                const audioData = new Int16Array(buffer.buffer);

                                // 创建AudioBuffer
                                const audioBuffer = audioContext.createBuffer(
                                    channels,
                                    audioData.length / channels,
                                    sampleRate
                                );

                                // 填充音频数据
                                for (let channel = 0; channel < channels; channel++) {
                                    const channelData = audioBuffer.getChannelData(channel);
                                    for (let i = 0; i < audioData.length; i++) {
                                        channelData[i] = audioData[i] / 32768; // 转换为[-1, 1]范围
                                    }
                                }

                                // 创建AudioBufferSourceNode并播放
                                const source = audioContext.createBufferSource();
                                source.buffer = audioBuffer;
                                source.connect(audioContext.destination);
                                source.start();

                                // 清空已处理的缓冲区
                                buffer = new Uint8Array();
                            }

                            return reader.read().then(processChunk);
                        }

                        return reader.read().then(processChunk);
                    })
                    .catch(error => {
                        console.error('Error:', error);
                    });
            };
        </script>
    </head>
    <body>
        <h1>实时音频流</h1>
        <p>正在播放实时音频...</p>
    </body>
    </html>
    '''


@app.route('/audio')
def audio():
    return Response(generate_audio(),
                    mimetype='audio/x-raw-int',
                    headers={
                        'Cache-Control': 'no-cache',
                        'Content-Type': 'audio/x-raw-int; rate=44100; channels=1; format=S16LE'
                    })


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, debug=True)
