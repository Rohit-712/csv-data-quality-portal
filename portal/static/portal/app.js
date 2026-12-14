const editor = document.querySelector("#editor");
if (editor) {
  const form = editor.querySelector("form");
  document.querySelectorAll(".cell").forEach((cell) => {
    cell.addEventListener("click", () => {
      const { row, col, value } = cell.dataset;
      form.elements.row.value = row;
      form.elements.column.value = col;
      form.elements.value.value = value;
      const header = document.querySelector("thead tr").cells[Number(col) + 1];
      document.querySelector("#cell-label").textContent = `Record ${row} · ${header.textContent}`;
      editor.showModal();
      form.elements.value.focus();
    });
  });
  document.querySelector("#cancel").addEventListener("click", () => editor.close());
}
