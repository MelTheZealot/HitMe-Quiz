"""Application entry point for HitMe Quiz."""

from src.engine.quiz_manager import QuizManager
from src.ui.app_window import AppWindow


def main() -> None:
    """Initialize the quiz manager and launch the desktop GUI."""
    manager = QuizManager()
    app = AppWindow(manager)
    app.mainloop()


if __name__ == "__main__":
    main()
