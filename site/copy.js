const copy = document.getElementById('copy');
copy.addEventListener('click', async () => {
  const text = document.getElementById('prompt');
  try {
    await navigator.clipboard.writeText(text.textContent);
    copy.textContent = 'Copied';
    setTimeout(() => { copy.textContent = 'Copy'; }, 2000);
  } catch {
    getSelection().selectAllChildren(text);
  }
});
