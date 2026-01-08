// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

contract AuthLog {
    event UserAuthenticated(address indexed user, string message);

    function logAuth(string memory message) public {
        emit UserAuthenticated(msg.sender, message);
    }
}
