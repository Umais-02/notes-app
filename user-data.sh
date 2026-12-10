#!/bin/bash
# EC2 user data: installs Docker and Jenkins on Ubuntu at first boot
exec > /var/log/user-data.log 2>&1
set -x
apt-get update
apt-get install -y docker.io git curl fontconfig
apt-get install -y openjdk-21-jre-headless || apt-get install -y default-jre-headless
systemctl enable --now docker
echo "deb [trusted=yes] https://pkg.jenkins.io/debian-stable binary/" > /etc/apt/sources.list.d/jenkins.list
apt-get update
apt-get install -y jenkins
usermod -aG docker jenkins
usermod -aG docker ubuntu
systemctl enable jenkins
systemctl restart jenkins
echo USER_DATA_DONE
