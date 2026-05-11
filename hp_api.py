"""HP Scanner API client - communicates with HP MFP scan box web service."""

import logging
import requests
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

logger = logging.getLogger(__name__)

BASE_PATH = "/hp/device/webservices/ext/svcmgt/com.litech.pss.spsscanbox/webservicetask"


class HPScanAPI:
    def __init__(self, host: str):
        self.host = host
        self.base_url = f"https://{host}{BASE_PATH}"
        self.session = requests.Session()
        self.session.verify = False
        self.session.headers.update({"Host": host.split(":")[0]})

    def read_new_docs(self, box_name: str, pin: str | None = None) -> dict:
        """Read list of new documents in a scan box."""
        params = {"action": "box"}
        data = {"operation": "READ_NEW_DOCS", "boxName": box_name, "pin": pin}
        resp = self.session.post(self.base_url, params=params, json=data, timeout=30)
        resp.raise_for_status()
        return resp.json()

    def download_file(self, file_path: str, pin: str | None = None) -> requests.Response:
        """Download a file from the scanner (streamed)."""
        params = {"filePath": file_path}
        if pin:
            params["pin"] = pin
        resp = self.session.get(self.base_url, params=params, stream=True, timeout=30)
        resp.raise_for_status()
        return resp
