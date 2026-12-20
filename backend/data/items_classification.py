class ItemClassification():
    """
    A class that gives an item their classified type.
    """
    filler = 0b00000
    """Item that is randomly picked by the get_filler_item function and placed into the game."""

    progression = 0b00001
    """Item that is extremely important to progress though the game."""

    useful = 0b00010
    """Item that is useful for the run, but won't have as much worry as progression items."""

    deprioritized = 0b10000
    """Item is important, but only for linear progression."""