import matplotlib


def configure_latex_fonts() -> None:
    """
    Configure matplotlib to use Computer Modern Roman fonts for all output formats.

    Shared plot styling for consistent typography across the experiment scripts.
    """
    matplotlib.rcParams.update(
        {
            "font.family": "serif",
            "font.serif": ["cmr10"],
            "text.usetex": False,
            "mathtext.fontset": "cm",
            "axes.formatter.use_mathtext": True,
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
        }
    )


