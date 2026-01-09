const AuthLog = artifacts.require("AuthLog");

module.exports = function (deployer) {
  deployer.deploy(AuthLog);
};
