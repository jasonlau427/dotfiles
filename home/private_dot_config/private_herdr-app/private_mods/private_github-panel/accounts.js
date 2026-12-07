export function parseAccounts(text) {
  const hosts = JSON.parse(text).hosts;
  if (!hosts || typeof hosts !== "object" || Array.isArray(hosts)) throw new Error("Unexpected GitHub CLI status");
  return Object.entries(hosts).flatMap(([host, accounts]) => {
    if (!Array.isArray(accounts)) throw new Error("Unexpected GitHub CLI status");
    return accounts.map(account => {
      if (typeof account.login !== "string" || !account.login) throw new Error("Unexpected GitHub CLI account");
      return { host, login: account.login, active: account.active === true, state: account.state };
    });
  });
}
