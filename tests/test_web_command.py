from euler.cli.app import build_streamlit_launch_command


def test_build_streamlit_launch_command() -> None:
    command, env = build_streamlit_launch_command(
        config_path="configs/default.yaml",
        use_mock=True,
        model="qwen3.8:27b",
        port=9000,
    )
    assert command[0]
    assert command[1:4] == ["-m", "streamlit", "run"]
    assert "--server.port" in command
    assert "9000" in command
    assert env["EULER_WEB_CONFIG_PATH"] == "configs/default.yaml"
    assert env["EULER_WEB_USE_MOCK"] == "true"
    assert env["EULER_WEB_MODEL"] == "qwen3.8:27b"

