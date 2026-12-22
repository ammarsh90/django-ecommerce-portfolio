// Adapted from public/experience.js. moving() is supplied by the storefront.
function moveRail(line, direction, single = false) {
  if (!line?.children.length) return;

  const max = line.scrollWidth - line.clientWidth;
  if (max <= 1) return;

  const current = Math.abs(line.scrollLeft);
  const [first, second] = line.children;
  const step = second
    ? Math.abs(first.offsetLeft - second.offsetLeft)
    : line.clientWidth;

  // Leave one card in view so the reader can follow the transition.
  const count = single ? 1 : Math.max(1, Math.round(line.clientWidth / step) - 1);
  const target = (Math.round(current / step) + direction * count) * step;
  let next = Math.max(0, Math.min(max, target));
  if (direction > 0 && current >= max - 3) next = 0;
  else if (direction < 0 && current < 3) next = max;

  const rtl = getComputedStyle(line).direction === "rtl";
  line.scrollTo({
    left: rtl ? -next : next,
    behavior: moving() ? "smooth" : "instant",
  });
}
