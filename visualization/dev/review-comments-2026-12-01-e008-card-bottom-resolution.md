# December 1 Dynamic Table review resolution

The E-008 public episode's mini scene uses the E-059 orbital asset. Its saved camera shifts the iframe upward by 80 px in the local review. A row resize callback was then resetting the iframe to the card's height, leaving an 80 px gap at the bottom.

The resize callback now positions the iframe without overwriting the width and height supplied by the saved camera placement. The archived comment was cleared from the active review pane. In Chrome, the iframe and card bottoms matched with the saved offset; they still matched after the records section grew.
