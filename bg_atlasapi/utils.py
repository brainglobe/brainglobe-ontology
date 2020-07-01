import json
import requests
import configparser
from tqdm.auto import tqdm


def check_internet_connection(
    url="http://www.google.com/", timeout=5, raise_error=True
):
    """
        Check that there is an internet connection

        :param url: url to use for testing (Default value = 'http://www.google.com/')
        :param timeout:  timeout to wait for [in seconds] (Default value = 5)
    """

    try:
        _ = requests.get(url, timeout=timeout)
        return True
    except requests.ConnectionError:
        if not raise_error:
            print("No internet connection available.")
        else:
            raise ConnectionError(
                "No internet connection, try again when you are connected to the internet."
            )
    return False


def retrieve_over_http(url, output_file_path):
    CHUNK_SIZE = 4096
    response = requests.get(url, stream=True)

    try:
        with tqdm.wrapattr(
            open(output_file_path, "wb"),
            "write",
            miniters=1,
            total=int(response.headers.get("content-length", 0)),
            desc=output_file_path.name,
        ) as fout:
            for chunk in response.iter_content(chunk_size=CHUNK_SIZE):
                fout.write(chunk)

    except requests.exceptions.ConnectionError:
        output_file_path.unlink()
        raise requests.exceptions.ConnectionError(
            f"Could not download file from {url}"
        )


def conf_from_url(url):
    text = requests.get(url).text
    config = configparser.ConfigParser()
    config.read_string(text)

    return config


def get_latest_atlases_version():
    # TODO download version from online

    versions = read_json("docs/atlases/latest_version.json")
    return versions


def read_json(path):
    with open(path, "r") as f:
        data = json.load(f)
    return data
