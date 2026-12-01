"""Tests for the main downloader and application entry point."""

import pytest
import sys

from yt_dl_cli.main import VideoDownloader


class DummyCore:
    """Dummy core for tests"""
    def __enter__(self):
        """Enter a context block."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Exit a context block."""
        return False

    @property
    def logger(self):
        """Return logger instance."""
        class L:
            def warning(self, *args, **kwargs):
                """Store the arguments of the latest warning."""
                self.last = args

            def critical(self, *args, **kwargs):
                """Store the arguments of the latest critical message."""
                self.last = args

        return L()


class DummyOrchestrator:
    """Dummy orchestrator for tests"""
    def __init__(self, *a, **k):
        """Initialize the orchestrator."""

    async def run(self):
        """Run the orchestrator."""
        return None


@pytest.mark.filterwarnings("ignore:coroutine.*was never awaited")
def test_download_keyboard_interrupt(monkeypatch):
    """Test download with KeyboardInterrupt."""
    # Мокаем DIContainer и orchestrator
    from yt_dl_cli import main

    monkeypatch.setattr(
        main.DIContainer, "create_downloader_core", lambda *a, **kw: DummyCore()
    )
    monkeypatch.setattr(
        main, "AsyncOrchestrator", lambda *a, **kw: DummyOrchestrator(*a, **kw)
    )

    # Подменим asyncio.run чтобы выбрасывал KeyboardInterrupt
    monkeypatch.setattr(
        main.asyncio, "run", lambda coro: (_ for _ in ()).throw(KeyboardInterrupt())
    )

    d = VideoDownloader()
    # Просто убеждаемся что KeyboardInterrupt не приводит к падению
    # (у тебя по коду - он ловится и логгируется, программа не падает)
    d.download()


@pytest.mark.filterwarnings("ignore:coroutine.*was never awaited")
def test_download_system_exit(monkeypatch):
    """Test download with SystemExit."""
    from yt_dl_cli import main

    monkeypatch.setattr(
        main.DIContainer, "create_downloader_core", lambda *a, **kw: DummyCore()
    )
    monkeypatch.setattr(
        main, "AsyncOrchestrator", lambda *a, **kw: DummyOrchestrator(*a, **kw)
    )
    # sys.exit вызывает SystemExit
    monkeypatch.setattr(
        main.asyncio, "run", lambda coro: (_ for _ in ()).throw(SystemExit(5))
    )
    d = VideoDownloader()
    with pytest.raises(SystemExit) as excinfo:
        d.download()
    assert excinfo.value.code == 5


@pytest.mark.filterwarnings("ignore:coroutine.*was never awaited")
def test_download_generic_exception(monkeypatch):
    """Test download with generic exception."""
    from yt_dl_cli import main

    logs = []

    class DummyLogger:
        def warning(self, msg):
            """Record a warning message."""
            logs.append(("warn", msg))

        def critical(self, msg):
            """Record a critical message."""
            logs.append(("crit", msg))

    class DummyCoreWithLogger(DummyCore):
        @property
        def logger(self):
            """Return a logger that records test messages."""
            return DummyLogger()

    monkeypatch.setattr(
        main.DIContainer,
        "create_downloader_core",
        lambda *a, **kw: DummyCoreWithLogger(),
    )
    monkeypatch.setattr(
        main, "AsyncOrchestrator", lambda *a, **kw: DummyOrchestrator(*a, **kw)
    )
    monkeypatch.setattr(
        main.asyncio, "run", lambda coro: (_ for _ in ()).throw(Exception("TestError"))
    )
    # Мокаем sys.exit чтобы не завершить pytest!
    monkeypatch.setattr(
        sys, "exit", lambda code=1: (_ for _ in ()).throw(SystemExit(code))
    )
    d = VideoDownloader()
    with pytest.raises(SystemExit) as excinfo:
        d.download()
    # Проверяем что логи записались
    assert any("crit" in l for l in logs)


@pytest.mark.filterwarnings("ignore:coroutine.*was never awaited")
def test_main_video_downloader_download(monkeypatch):
    """Test main VideoDownloader.download() with successful download."""
    from yt_dl_cli import main

    class DummyCore:
        def __enter__(self):
            """Return the mock core for the context block."""
            return self

        def __exit__(self, exc_type, exc_val, exc_tb):
            """Exit the context without suppressing exceptions."""
            return False

        @property
        def logger(self):
            """Return a no-op logger for the test."""
            class L:
                def warning(self, *a, **k):
                    """Ignore warning messages."""
                    pass

                def critical(self, *a, **k):
                    """Ignore critical messages."""
                    pass

            return L()

    # --- Ключевой момент: возвращаем корутину!
    async def dummy_run():
        """Complete the mock asynchronous operation."""
        return None

    class DummyOrchestratorAsync(DummyOrchestrator):
        async def run(self):  # noqa
            """Run the mock asynchronous operation."""
            return await dummy_run()

    monkeypatch.setattr(
        main.DIContainer, "create_downloader_core", lambda *a, **k: DummyCore()
    )
    monkeypatch.setattr(
        main, "AsyncOrchestrator", lambda *a, **k: DummyOrchestratorAsync(*a, **k)
    )
    # Можно оставить так (настоящий asyncio.run), потому что run теперь awaitable
    downloader = main.VideoDownloader()
    downloader.download()


@pytest.mark.filterwarnings("ignore:coroutine.*was never awaited")
def test_main_main_function_invokes_download(monkeypatch):
    """Test main() function invokes VideoDownloader.download()."""
    from yt_dl_cli import main

    called = {}

    class DummyDownloader:
        def __init__(self):
            """Record that the downloader was initialized."""
            called["init"] = True

        def download(self):
            """Record that the download method was called."""
            called["download"] = True

    # Мокаем VideoDownloader внутри main.py
    monkeypatch.setattr(main, "VideoDownloader", DummyDownloader)

    main.main()
    assert called.get("init")
    assert called.get("download")
