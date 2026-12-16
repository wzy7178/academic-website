// Without JavaScript the same links jump to fully visible project panels.
const stages = [...document.querySelectorAll('.flow-node')];
function selectStage(active) {
  for (const stage of stages) {
    const selected = stage === active;
    stage.setAttribute('aria-expanded', String(selected));
    document.getElementById(stage.hash.slice(1)).hidden = !selected;
  }
}
function stageFromLocation() {
  return stages.find(stage => stage.hash === location.hash) || stages[0];
}
for (const stage of stages) {
  stage.addEventListener('click', event => {
    if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    selectStage(stage);
  });
}
selectStage(stageFromLocation());
window.addEventListener('hashchange', () => selectStage(stageFromLocation()));
