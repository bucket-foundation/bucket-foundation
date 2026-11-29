import { expect, test } from "@playwright/test";
import { mockApi, seeded, signIn } from "./mock";

const QUIZ = { reason: "travel", deadline: "3", minutes: "5", level: "new", days: "5", time: "evening", focus: "speak", tried: "apps" };

test("quiz runs eight questions with a midway break before languages", async ({ page }) => {
  await mockApi(page);
  const sent: string[] = [];
  await page.route("**/api/events", (route) => {
    const e = JSON.parse(route.request().postData() ?? "{}").events?.[0];
    if (e?.name === "onboarding_view") sent.push(e.detail);
    return route.fulfill({ json: { ok: true } });
  });
  await signIn(page);
  await page.getByTestId("heard-tiktok").click();
  for (const [id, value] of Object.entries(QUIZ)) {
    await expect(page.getByTestId("quiz")).toHaveAttribute("data-question", id);
    await page.getByTestId(`quiz-${id}-${value}`).click();
    if (id === "level") {
      await expect(page.getByTestId("motivation")).toContainText("5 minutes a day");
      await page.getByTestId("motivation-next").click();
    }
  }
  await expect(page.getByTestId("new-system")).toBeVisible();
  await expect.poll(() => sent).toEqual(expect.arrayContaining(["heard_about", "quiz_reason", "motivation", "quiz_tried", "languages"]));
});

test("plan echoes answers, one word, then the paywall", async ({ page }) => {
  await mockApi(page, { entitled: false, branches: seeded() });
  await page.addInitScript((q) => {
    localStorage.setItem("pl.heard", "friend");
    localStorage.setItem("pl.quiz", JSON.stringify(q));
  }, QUIZ);
  await signIn(page);
  await page.goto("/app/en-es-fr/plan");
  await expect(page.getByTestId("plan-screen")).toContainText("Spanish and French in 3 months");
  await expect(page.getByTestId("plan-screen")).toContainText("5 minutes, 5 days a week, evening");
  await page.getByTestId("commit-goal").click();
  const lesson = page.getByTestId("micro-lesson");
  await expect(lesson).toBeVisible({ timeout: 60_000 });
  const word = (await lesson.locator("h1").textContent()) ?? "";
  await page.getByTestId("micro-input").fill(word);
  await page.getByTestId("micro-check").click();
  await page.getByTestId("micro-done").click();
  await expect(page.getByTestId("paywall")).toBeVisible();
});
