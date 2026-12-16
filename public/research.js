// Keep direct links to individual research papers usable.
function openLinkedProject() {
  const project = document.getElementById(location.hash.slice(1));
  const notes = project?.matches(".topic-paper") && project.querySelector("details");
  if (notes) {
    notes.open = true;
    project.scrollIntoView();
  }
}
openLinkedProject();
window.addEventListener("hashchange", openLinkedProject);
