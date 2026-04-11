<script>
  import { withDB, NS, DB } from "$lib/surreal.js";

  let email = $state("");
  let password = $state("");
  let output = $state("ここに結果が表示されます");

  function show(data) {
    output = typeof data === "string" ? data : JSON.stringify(data, null, 2);
  }

  async function register() {
    try {
      const token = await withDB((db) =>
        db.signup({
          namespace: NS,
          database: DB,
          access: "account",
          variables: { email, password },
        })
      );
      show({ result: "登録成功", token });
    } catch (err) {
      show("エラー: " + (err.message ?? err));
    }
  }

  async function login() {
    try {
      const token = await withDB((db) =>
        db.signin({
          namespace: NS,
          database: DB,
          access: "account",
          variables: { email, password },
        })
      );
      show({ result: "ログイン成功", token });
    } catch (err) {
      show("エラー: " + (err.message ?? err));
    }
  }
</script>

<main>
  <h1>SurrealDB ログインテスト (Svelte)</h1>

  <label for="email">Email</label>
  <input id="email" type="email" bind:value={email} placeholder="test@example.com" />

  <label for="password">Password</label>
  <input id="password" type="password" bind:value={password} placeholder="password" />

  <div class="buttons">
    <button onclick={register}>新規登録</button>
    <button onclick={login}>ログイン</button>
  </div>

  <h2>結果</h2>
  <pre>{output}</pre>
</main>

<style>
  main {
    font-family: sans-serif;
    max-width: 480px;
    margin: 60px auto;
    padding: 0 16px;
  }
  h1 { font-size: 1.2rem; }
  input {
    display: block;
    width: 100%;
    padding: 8px;
    margin: 8px 0;
    box-sizing: border-box;
  }
  .buttons { margin-top: 4px; }
  button {
    padding: 8px 20px;
    margin: 4px 4px 0 0;
    cursor: pointer;
  }
  pre {
    background: #f4f4f4;
    padding: 12px;
    font-size: 0.85rem;
    overflow-x: auto;
    white-space: pre-wrap;
    word-break: break-all;
  }
</style>
