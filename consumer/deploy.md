## Install

### 1.- Install docker

Install docker.

```bash
sudo apt-get update
sudo apt-get install docker-compose-plugin
```

Install docker compose.

```bash
sudo curl -L "https://github.com/docker/compose/releases/download/v2.27.0/docker-compose-$(uname -s)-$(uname -m)" \
  -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose
```

Add your user to the Docker group

```bash
sudo usermod -aG docker $USER
newgrp docker
```

### 2.- Set Environment Variables

Make the .env file.

### 3.- Build and run

Build the image.

```bash
docker-compose up -d --build
```

Check that it’s running:

```bash
docker ps
```

### 4.- Firewall and Ports

```bash
sudo ufw allow OpenSSH
sudo ufw allow 1883/tcp  # MQTT
sudo ufw allow 5432/tcp  # PostgreSQL (optional, internal only)
sudo ufw enable
```

### 5.- Keep it running after reboot

```bash
sudo systemctl enable docker
```