module.exports = {
  networks: {
      development: {
          host: "127.0.0.1",
          port: 8545, // Ganache default port
          network_id: "*"
      }
  },
  compilers: {
      solc: {
          version: "0.8.0", // Ensure this matches your Solidity version
          settings: {
              optimizer: {
                  enabled: true,
                  runs: 200
              }
          }
      }
  }
};
