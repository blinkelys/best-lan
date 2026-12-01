# Hardware setup
## Introduction
For this project, we needed to install and configure ubuntu (linux distro) on a laptop for server services.

## Making the install media
Head to https://ubuntu.com/download/server and download the latest ubuntu server release (or LTS).

To simply the ISO conversion, install a tool called rufus aswell: https://rufus.ie/en/

Attach your drive to the device and open rufus. Make sure the correct drive is selected in the tool, then import the ubuntu ISO via the file explorer.

Leave all the settings as is, and press START.

## Installing the OS
Insert the USB drive into your server device.

On your device, access the bios. Find boot order, then push the drive to the top. This is the most reliable way to force it to boot into the installer. Save and restart (F10).

You should now be in the Ubuntu installer.

### Language
Start by selecting the installer language. In our case, we will use English.

### Installer update
You may be promted to update the installer. This is not necessary. You can manually update the packages afterwards (and you will).

### Keyboard layout
You will be promted to select a keyboard layout. Choose the one that fits your keyboard. In most cases it will be Norwegian - Norwegian.

### Installation type
Choose the standard install. This provides a lot of the tools we need to run the services, including git, python and more.

### Network configuration
The default is set to dchp and since our server will only run a discord bot which is not dependant on a static ip, you can keep it as such. 
In some cases (for example local ssh, web services and more) you may need to assign a static ip.
The best way to configure this is via the network.conf file after the install. The network configuration in the installer is nutoriously unstable.

### Proxy
Leave as is, we will use the standard ubuntu dependency service. (APT)

### Mirror
The mirror is simply a network test, dont touch anything, you can skip the step or wait for it to confirm your mirror.

### Storage
Storage is already configured for this project, we do not need to change it or add encryption. The storage is layed out in a standard LVM system without encryption.

### User creation
Name your device, set your auth config and continue.

### Ubuntu pro
We do not need this. Skip.

### Open ssh
Select yes and continue, we will not use ssh keys as the primary auth source. 
In addition we will not use local ssh (since we do not have a static ip and issues with the network segmentation) so in reality you dont really need this service..

### Extra features
We do not need any of these, skip.

### Install
Please select install and reboot. Wait for the installer to finish, then it should automatically reboot. When it is rebooting, remove the installation media (you will be promted to if you dont).

### Login
You should now be on a login screen. This means ubuntu server has been installed correctly. Sign in with the credentials you defined in the installer.

## Server setup
### Updates
Run:
sudo apt update
sudo apt upgrade -y

This fetches the most recent packages from the register and installes the updates.

### Tools
To make sure we have all the tools we need, run the following command to install them:
sudo apt install -y git python3 python3-venv python3-pip openssh-server

And verify with:
python3 --version
git --version

You should be returned a version for the package. If not, go back to the updates section.

### User
Add a dedicated user to seperate the discord bot service from the rest of the system. Run the following:
sudo adduser discord

Also make the folder to host the files in:
sudo mkdir -p /opt/discord
sudo chown discord:discord /opt/discord

This makes a folder in the /opt directory and gives the new discord user ownership of it. (Meaning it can read / write to it).

### Configure tailscale
To make access easy, we use a tool called tailscale. It allows you to acces the server via the internet without having to open ports.
Head to: https://login.tailscale.com/start and make a user.

Press the "Add device button" and choose linux server.

Disable tags, then press generate install script. Copy it and run it. This installs the package and authenticates the token.

You can now access your services by running:
ssh <tailscale ip or hostname>

### Adding the project
Start by switching to the user:
sudo -iu discordbot

Head to the directory we made for the bot:
cd /opt/discord

You will likely need to generate a ssh key for the server to be able to clone your own repositiory from github. This is NOT covered in this guide.

Clone your repository:
git clone <repo-link>

Enter the directory:
cd <dirname>

### Check your files
Run ls -a to see all the files in the project root. If you see all the files you expect, git has cloned succesfully.

### Python virtual environment
Still logged in as the discord user, create a python venv:
python3 -m venv .venv

And activate with:
source .venv/bin/activate

### Python upgrades
Update python/pip with:
python -m pip install --upgrade pip

### Install requirements
Install your project requriements from requirements.txt via:
pip install -r requirements.txt

Check all installed packages:
pip list

### Configure your discord bot
In the discord developer panel, make a new team for your group, then a new bot.

Under the bot tab, press reset token then copy it. (DO NOT SHARE!)
https://discord.com/developers/home

### .env
Exit your discord user temporarily to gain editing permissions. You can exit it by writing exit, or su <main username>

Now lets create the configuration folder:

exit
sudo mkdir -p /etc/discord
sudo nano /etc/discord/bot.env

Inside the file, add:
DISCORD_TOKEN=PASTE_YOUR_REAL_TOKEN_HERE

Save using:
- Ctrl + O
- Enter
- Ctrl + X

Set secure permissions:
sudo chown root:discord /etc/discord/bot.env
sudo chmod 640 /etc/discord/bot.env

This ensures the configuration file isn't readable by every user on the server.

### Test the bot
Test the bot manually first.

Switch back to the bot user:
sudo -iu discord

Go to the project directory:
cd /opt/discord

Load the virtual environment:
source .venv/bin/activate

Load the token into your environment:
set -a
source /etc/discord/bot.env
set +a

Run the bot:
python bot.py

### Creating the system service
To ensure operational status and updating of the bot we will configure a systemd service.

Exit the discord user:
exit

Create the service file:
sudo nano /etc/systemd/system/discord.service

Paste the following:
[Unit]
Description=Discord Community Bot
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=discord
Group=discord

WorkingDirectory=/opt/discord
EnvironmentFile=/etc/discord/bot.env

ExecStart=/opt/discord/.venv/bin/python /opt/discord/bot.py

Restart=on-failure
RestartSec=5

NoNewPrivileges=true
PrivateTmp=true

[Install]
WantedBy=multi-user.target

----
Save the file and reload the systemd service:
sudo systemctl daemon-reload

Enable start at boot:
sudo systemctl enable discord.service

Start the service:
sudo systemctl start discord.service

Check status:
sudo systemctl status discord.service

#### Test autostart
Force restart your server and check that the discord service starts up again afterwards.

### Configure contineous operation
Lets configure our server so it doesnt shutdown by itself or by userfault. Start by editing:
sudo nano /etc/systemd/logind.conf

Set the following flags:
HandlePowerKey=ignore
HandlePowerKeyLongPress=ignore
HandleRebootKey=ignore
HandleRebootKeyLongPress=ignore
HandleSuspendKey=ignore
HandleSuspendKeyLongPress=ignore
HandleHibernateKey=ignore
HandleHibernateKeyLongPress=ignore
HandleLidSwitch=ignore
HandleLidSwitchExternalPower=ignore
HandleLidSwitchDocked=ignore

Save and restart systemd component:
sudo systemctl restart systemd-logind

### Basic maintanance
Check disk space:
df -h

Check memory usage:
free -h

Check CPU:
top

Regularly update with:
sudo apt update
sudo apt upgrade

Reboot sometimes if an update requires it (remember to notify your staff and users if applicable):
sudo reboot

