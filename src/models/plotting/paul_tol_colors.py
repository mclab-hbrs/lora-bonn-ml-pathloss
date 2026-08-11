"""
Paul Tol Color Schemes for Scientific Visualization

Implementation of Paul Tol's qualitative, sequential, and diverging color schemes
for scientific data visualization. These schemes are designed to be colorblind-friendly
and provide good contrast in both print and digital formats.

Based on: https://sronpersonalpages.nl/~pault/
"""

from typing import List


class PaulTolColors:
    """
    Paul Tol color schemes with colorblind-friendly palettes.
    """
    
    # Bright qualitative scheme (up to 7 colors)
    BRIGHT = [
        '#4477AA',  # Blue
        '#EE6677',  # Red  
        '#228833',  # Green
        '#CCBB44',  # Yellow
        '#66CCEE',  # Cyan
        '#AA3377',  # Purple
        '#BBBBBB'   # Grey
    ]
    
    # High contrast qualitative scheme (up to 3 colors)
    HIGH_CONTRAST = [
        '#004488',  # Blue
        '#DDAA33',  # Yellow
        '#BB5566'   # Red
    ]
    
    # Vibrant qualitative scheme (up to 7 colors)  
    VIBRANT = [
        '#EE7733',  # Orange
        '#0077BB',  # Blue
        '#33BBEE',  # Cyan
        '#EE3377',  # Magenta
        '#CC3311',  # Red
        '#009988',  # Teal
        '#BBBBBB'   # Grey
    ]
    
    # Muted qualitative scheme (up to 9 colors)
    MUTED = [
        '#CC6677',  # Rose
        '#332288',  # Indigo
        '#DDCC77',  # Sand
        '#117733',  # Green
        '#88CCEE',  # Cyan
        '#882255',  # Wine
        '#44AA99',  # Teal
        '#999933',  # Olive
        '#AA4499'   # Purple
    ]
    
    # Light qualitative scheme (up to 9 colors)
    LIGHT = [
        '#77AADD',  # Light blue
        '#EE8866',  # Light orange
        '#EEDD88',  # Light yellow
        '#FFAABB',  # Light pink
        '#99DDFF',  # Light cyan
        '#44BB99',  # Light teal
        '#BBCC33',  # Light green
        '#AAAA00',  # Light olive
        '#DDDDDD'   # Light grey
    ]
    
    @classmethod
    def get_qualitative_colors(cls, n_colors: int) -> List[str]:
        """
        Get n colors from the most appropriate qualitative scheme.
        
        Args:
            n_colors: Number of colors needed
            
        Returns:
            List of hex color codes
            
        Raises:
            ValueError: If n_colors > 9
        """
        if n_colors <= 0:
            return []
        elif n_colors <= 3:
            return cls.HIGH_CONTRAST[:n_colors]
        elif n_colors <= 7:
            return cls.BRIGHT[:n_colors] 
        elif n_colors <= 9:
            return cls.MUTED[:n_colors]
        else:
            raise ValueError("Paul Tol qualitative schemes support maximum 9 colors")