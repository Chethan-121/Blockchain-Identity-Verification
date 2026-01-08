// Ensure Web3 is available
if (typeof window.ethereum === 'undefined') {
    alert("❌ MetaMask is not installed!");
}

const web3 = new Web3(window.ethereum);

// ✅ Target Ganache address (second account)
const recipientAddress = "0x944F5B4CAf9cf442623eCa8088e1AF8105e3FA82";

/**
 * Sends 1 ETH from connected MetaMask wallet to another Ganache address
 */
async function sendTransaction() {
    const statusEl = document.getElementById("status");

    try {
        // Request MetaMask account
        const accounts = await ethereum.request({ method: 'eth_requestAccounts' });
        const senderAddress = accounts[0];
        document.getElementById("userAddr").innerText = senderAddress;

        // Validate address
        if (!web3.utils.isAddress(recipientAddress)) {
            throw new Error("❌ Invalid recipient address.");
        }

        // Ensure on Ganache (chainId 1337 or 5777)
        const chainId = await web3.eth.getChainId();
        if (chainId !== 1337 && chainId !== 5777) {
            statusEl.innerHTML = `<div class="alert alert-warning">⚠️ Please switch MetaMask to Ganache (localhost 8545).</div>`;
            return;
        }

        // Build & send transaction
        const result = await web3.eth.sendTransaction({
            from: senderAddress,
            to: recipientAddress,
            value: web3.utils.toWei('1', 'ether')
        });

        statusEl.innerHTML = `
            <div class="alert alert-success">
                ✅ 1 ETH sent to <strong>${recipientAddress}</strong><br>
                <strong>Tx Hash:</strong><br>
                <code>${result.transactionHash}</code>
            </div>`;
    } catch (error) {
        console.error("Transaction error:", error);
        statusEl.innerHTML = `
            <div class="alert alert-danger">
                ❌ Transaction failed:<br>${error.message}
            </div>`;
    }
}
