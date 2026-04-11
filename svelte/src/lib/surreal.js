import { Surreal } from "surrealdb";

const URL = import.meta.env.VITE_SURREAL_URL;
const NS  = import.meta.env.VITE_SURREAL_NS;
const DB  = import.meta.env.VITE_SURREAL_DB;

export async function withDB(fn) {
  const db = new Surreal();
  try {
    await db.connect(URL);
    await db.use({ namespace: NS, database: DB });
    return await fn(db);
  } finally {
    await db.close();
  }
}

export { NS, DB };
