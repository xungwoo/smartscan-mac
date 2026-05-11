# SmartScan

HP 복합기(MFP) 스캔박스에서 스캔된 문서를 다운로드하는 macOS CLI 도구입니다.

## Installation

[Releases](https://github.com/xungwoo/smartscan-mac/releases) 페이지에서 최신 바이너리를 다운로드합니다.

```bash
# 다운로드
curl -L https://github.com/xungwoo/smartscan-mac/releases/latest/download/smartscan -o smartscan

# 실행 권한 부여
chmod +x smartscan

# PATH에 설치 (선택)
sudo mv smartscan /usr/local/bin/
```

## Setup

최초 실행 시 `~/.smartscan/config.toml` 설정 파일이 자동 생성됩니다.

```bash
smartscan config --edit
```

스캐너 IP, 스캔박스 이름, PIN을 입력하세요.

```toml
[connection]
ip = "192.168.1.100"
box_name = "MyBox"
# pin = "0000"

[settings]
download_folder = "~/SmartScan"
```

## Usage

```bash
# 스캔박스의 새 문서 목록 확인
smartscan scan

# 모든 새 문서 다운로드
smartscan download

# 다운로드 후 폴더 열기
smartscan download --open

# 현재 설정 확인
smartscan config

# 설정 파일 편집
smartscan config --edit
```

## Build from Source

Python 3.10+ 환경이 필요합니다.

```bash
git clone https://github.com/xungwoo/smartscan-mac.git
cd smartscan-mac
./build.sh
```

빌드 결과물은 `dist/smartscan`에 생성됩니다.

## License

MIT
