const threads = [
  {
    id: 1,
    userName: "Anonym",
    email: "anonym@example.com",
    homePage: "",
    createdAt: "2022-05-22T19:30:00Z",
    text: "Каждый из нас понимает очевидную вещь: семантический разбор внешних противодействий представляет широкие возможности.",
    replies: [
      {
        id: 2,
        userName: "Rum_B",
        email: "rum.b@example.com",
        homePage: "https://example.com/rum",
        createdAt: "2022-05-22T19:43:00Z",
        text: "Внезапно, тщательные исследования конкурентов представляют собой яркий пример континентально-европейского типа политической культуры.",
        replies: [
          {
            id: 3,
            userName: "Anonym",
            email: "anonym@example.com",
            homePage: "",
            createdAt: "2022-05-22T20:21:00Z",
            text: "Внезапно, тщательные исследования конкурентов, которые представляют собой яркий пример...",
            quote: "Внезапно, тщательные исследования конкурентов представляют собой яркий пример континентально-европейского типа политической культуры.",
            replies: [
              {
                id: 4,
                userName: "Idea",
                email: "idea@example.com",
                homePage: "",
                createdAt: "2022-05-22T20:40:00Z",
                text: "Предварительные выводы <strong>неутешительны</strong>: убеждённость некоторых оппонентов, а также <i>политического</i> процесса.",
                replies: [],
              },
            ],
          },
        ],
      },
    ],
  },
  {
    id: 5,
    userName: "MiraCode",
    email: "mira@example.com",
    homePage: "https://mira.example.com",
    createdAt: "2022-05-23T08:12:00Z",
    text: "Можно оставить <code>inline code</code> и ссылку: <a href=\"https://example.com\" title=\"Example\">example</a>.",
    attachment: { type: "image", name: "preview.png" },
    replies: [
      {
        id: 6,
        userName: "Nora",
        email: "nora@example.com",
        homePage: "",
        createdAt: "2022-05-23T09:05:00Z",
        text: "Согласна, каскад ответов должен читаться без потери контекста.",
        replies: [],
      },
    ],
  },
  {
    id: 7,
    userName: "Alex77",
    email: "alex77@example.com",
    homePage: "",
    createdAt: "2022-05-21T16:02:00Z",
    text: "Прикладываю текстовый файл к корневому комментарию.",
    attachment: { type: "text", name: "notes.txt" },
    replies: [],
  },
];

const extraRoots = Array.from({ length: 26 }, (_, index) => {
  const number = index + 1;
  const day = String((index % 27) + 1).padStart(2, "0");
  return {
    id: 100 + number,
    userName: `User${String(number).padStart(2, "0")}`,
    email: `user${String(number).padStart(2, "0")}@example.com`,
    homePage: number % 3 === 0 ? `https://user${number}.example.com` : "",
    createdAt: `2022-04-${day}T10:${String(index % 60).padStart(2, "0")}:00Z`,
    text: `Корневой комментарий ${number} для проверки таблицы, сортировки и пагинации.`,
    replies: [],
  };
});

export const mockComments = [...threads, ...extraRoots];
