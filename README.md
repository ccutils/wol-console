# Wake-on-LAN Console

[🇨🇳 简体中文 (Simplified Chinese)](README_zh.md)

Wake-on-LAN Console is a web-based application built with Flask that allows you to manage and wake up devices over your network using the Wake-on-LAN (WOL) protocol.

## Features

- **Device Management**: Add, edit, and remove devices (PCs/Servers) with their MAC and IP addresses.
- **Wake on LAN**: One-click wake up for configured devices.
- **User Authentication**: Secure login and registration system using `Flask-Login`.
- **Admin Controls**: Manage user registrations and system access.
- **Internationalization (i18n)**: Fully supports both English and Chinese languages (`Flask-Babel`).

## Technology Stack

- **Backend**: Python 3, Flask, SQLAlchemy, SQLite
- **Frontend**: HTML/CSS/JavaScript, Jinja2 Templates
- **Core Package**: `wakeonlan` for sending magic packets

## Installation and Deployment

1. Clone the codebase and navigate to the project directory:
   ```bash
   git clone https://github.com/ccutils/wol-console.git
   cd wol-console
   ```

2. Create and activate a virtual environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

3. Install the dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Run the application (Recommended way using gunicorn):
   ```bash
   pip install gunicorn
   gunicorn -w 4 -b 0.0.0.0:5000 app:app
   ```
   *(Alternative for development mode: `python app.py`)*

## Usage

1. Open your web browser and go to `http://localhost:5000` (or your configured host and port).
2. Register a new account or log in.
3. Add your devices by providing their Name, MAC Address, and Broadcast IP.
4. Click the "Wake" button to send a Magic Packet to the target device.

## License

This project is open-source and available under the [Apache License 2.0](LICENSE).
