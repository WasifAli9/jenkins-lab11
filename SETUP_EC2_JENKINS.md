# EC2 + Jenkins Setup (Assignment 3)

Your current AWS IAM user `ORION_User` cannot create EC2 instances
(`ec2:RunInstances` / `ec2:DescribeVpcs` denied). Use one of the paths below.

## Path A — Grant IAM (so the assistant can create EC2)

Attach a policy that allows at least:

- `ec2:*` (or a tighter set: RunInstances, CreateSecurityGroup, AuthorizeSecurityGroupIngress, CreateKeyPair, Describe*, CreateTags)
- `iam:PassRole` only if using an instance profile

Then reply in chat: **retry AWS**.

## Path B — Create EC2 yourself (Console, ~10 minutes)

1. Region: prefer **ap-south-1** (Mumbai) or your usual region.
2. Launch instance:
   - AMI: Ubuntu Server 22.04 LTS
   - Type: **t3.medium** (t3.small may be tight for Jenkins + Docker)
   - Key pair: create/download `.pem`
   - Storage: 30 GB gp3
3. Security group inbound:
   - SSH `22` from your IP
   - Custom TCP `8080` from your IP (Jenkins)
   - Custom TCP `5000` from your IP (optional, app demo)
4. Advanced → User data: paste contents of `scripts/ec2-userdata.sh`
5. Launch, wait ~5–8 minutes for cloud-init.
6. SSH in and get Jenkins password:

```bash
sudo cat /var/lib/jenkins/secrets/initialAdminPassword
# or
cat ~/jenkins-initial-password.txt
```

7. Open `http://<EC2_PUBLIC_IP>:8080` → Install suggested plugins.
8. Install extra plugins: **Pipeline**, **Docker Pipeline**, **Docker**, **Git**, **GitHub**, **JUnit**, **Email Extension** (for later).
9. Manage Jenkins → Tools / Shell: ensure `docker` works for user `jenkins`:

```bash
sudo usermod -aG docker jenkins
sudo systemctl restart jenkins
sudo -u jenkins docker ps
```

10. New Item → Pipeline → Pipeline script from SCM → Git:
    - Repo: `https://github.com/WasifAli9/jenkins-lab11.git`
    - Script path: `Jenkinsfile`
11. GitHub webhook:
    - Repo → Settings → Webhooks → Add webhook
    - Payload URL: `http://<EC2_PUBLIC_IP>:8080/github-webhook/`
    - Content type: `application/json`
    - Event: Just the push event

## Path C — Student / free-tier AWS account

If `ORION_User` is a shared/org account without EC2, create the instance in your
own AWS Educate / free-tier account using Path B.
