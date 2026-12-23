// Fill in the message as the visitor types. Nothing leaves the page.
const user = document.getElementById('user');
if (user) {
  const write = () => {
    const site = document.querySelector('input[name=site]:checked').value;
    const name = user.value.trim().replace(/[^\w-]/g, '') || 'your_name';
    document.getElementById('prompt').textContent = `Review my last 50 ${site} games and coach me. My username is ${name}.`;
  };
  user.addEventListener('input', write);
  document.querySelectorAll('input[name=site]').forEach((r) => r.addEventListener('change', write));
}
const copy = document.getElementById('copy');
const label = copy.textContent;
copy.addEventListener('click', async () => {
  const text = document.getElementById('prompt');
  try {
    await navigator.clipboard.writeText(text.textContent);
    copy.textContent = 'Copied';
    setTimeout(() => { copy.textContent = label; }, 2000);
  } catch {
    getSelection().selectAllChildren(text);
  }
});
