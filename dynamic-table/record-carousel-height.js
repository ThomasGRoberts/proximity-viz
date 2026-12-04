export function reserveTallestCard(grid, cards, blanks = []) {
  if (!grid.isConnected || !cards.length) return 0;
  const hidden = cards.map(card => card.hidden);
  const blankHidden = blanks.map(blank => blank.hidden);
  grid.style.minHeight = "0px";
  cards.forEach(card => { card.hidden = false; card.style.visibility = "hidden"; });
  blanks.forEach(blank => { blank.hidden = true; });
  const tallest = Math.max(...cards.map(card => card.getBoundingClientRect().height));
  const style = getComputedStyle(grid);
  const verticalSpace = [style.paddingTop, style.paddingBottom, style.borderTopWidth, style.borderBottomWidth]
    .reduce((sum, value) => sum + (parseFloat(value) || 0), 0);
  cards.forEach((card, position) => { card.hidden = hidden[position]; card.style.removeProperty("visibility"); });
  blanks.forEach((blank, position) => { blank.hidden = blankHidden[position]; });
  const reserved = Math.ceil(tallest + verticalSpace);
  grid.style.minHeight = `${reserved}px`;
  return reserved;
}
