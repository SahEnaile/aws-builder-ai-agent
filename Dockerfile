
FROM hashicorp/terraform:1.12.2 AS terraform

FROM debian:trixie-slim AS infra

WORKDIR /workspace

RUN apt-get update \
    && apt-get upgrade -y \
    && apt-get install -y --no-install-recommends \
    curl \
    unzip \
    ca-certificates \
    openssh-client \
    git \
    groff \
    less \
    && rm -rf /var/lib/apt/lists/*

COPY --from=terraform /bin/terraform /usr/local/bin/terraform

RUN curl -fsSL \
    "https://awscli.amazonaws.com/awscli-exe-linux-$(uname -m).zip" \
    -o /tmp/awscliv2.zip \
    && unzip -q /tmp/awscliv2.zip -d /tmp \
    && /tmp/aws/install \
    && rm -rf /tmp/aws /tmp/awscliv2.zip

RUN mkdir -p /home/infra/.aws /home/infra/.ssh

ENV HOME=/home/infra
ENV AWS_PAGER=""
ENV AWS_EC2_METADATA_DISABLED=true

CMD ["bash"]



FROM python:3.11-slim-bookworm AS app

WORKDIR /app

ENV PYTHONUNBUFFERED=1
ENV PLAYWRIGHT_BROWSERS_PATH=/ms-playwright
ENV QT_QPA_PLATFORM=xcb

RUN apt-get update && apt-get install -y \
    libatomic1 \
    libgl1 \
    libegl1 \
    libdbus-1-3 \
    libxkbcommon-x11-0 \
    libxcb-cursor0 \
    libxcb-xinerama0 \
    libxcb-icccm4 \
    libxcb-image0 \
    libxcb-keysyms1 \
    libxcb-render-util0 \
    libxcb-shape0 \
    libxcb-xkb1 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

RUN python -m playwright install --with-deps chromium

COPY . .

CMD ["python", "-m", "src.main"]
