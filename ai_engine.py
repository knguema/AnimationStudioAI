import requests
from config import COMFYUI_URL


def check_connection():
    try:
        response = requests.get(
            f"{COMFYUI_URL}/system_stats",
            timeout=3
        )

        response.raise_for_status()
        return True

    except requests.RequestException:
        return False


def submit_workflow(workflow):
    response = requests.post(
        f"{COMFYUI_URL}/prompt",
        json={"prompt": workflow},
        timeout=30
    )

    response.raise_for_status()
    return response.json()


def get_history(prompt_id):
    response = requests.get(
        f"{COMFYUI_URL}/history/{prompt_id}",
        timeout=10
    )

    response.raise_for_status()
    return response.json()