document.querySelectorAll(".btn-copiar").forEach((botao) => {
    botao.addEventListener("click", () => {
        const alvoId = botao.getAttribute("data-target");
        const texto = document.getElementById(alvoId).innerText;

        navigator.clipboard.writeText(texto).then(() => {
            const original = botao.textContent;
            botao.textContent = "Copiado!";
            setTimeout(() => {
                botao.textContent = original;
            }, 1500);
        });
    });
});