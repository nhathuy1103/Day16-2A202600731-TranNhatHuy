# Bao Cao So Sanh ReAct Va Reflexion

Nguon so lieu hien tai: `outputs/hotpot_dev_100_v2/report.json`

- Dataset: `data/hotpot_dev_converted_100.json`
- So cau hoi: 100
- So records: 200, vi moi cau hoi duoc chay qua 2 agent la ReAct va Reflexion
- Mode: mock benchmark
- Gia uoc tinh dung trong bang cost: `$0.0006 / 1K tokens`

## Bang So Sanh ReAct Va Reflexion Agent

| Metric | ReAct | Reflexion | Delta |
|---|---:|---:|---:|
| EM | 1.0 | 1.0 | 0.0 |
| Avg attempts | 1.0 | 1.0 | 0.0 |
| Avg tokens | 385 | 505 | +120 |
| Avg latency (ms) | 200 | 290 | +90 |

## Giai Thich Metric

| Metric | Y nghia |
|---|---|
| EM | Exact Match, ty le cau tra loi trung voi dap an dung sau khi danh gia. Gia tri 1.0 nghia la dung 100%. |
| Avg attempts | So lan thu trung binh cho moi cau hoi. Reflexion co the cao hon ReAct vi duoc phep tu phan chieu va thu lai. |
| Avg tokens | So token trung binh ma agent su dung cho moi record. Token cang cao thi chi phi goi LLM cang cao. |
| Avg latency (ms) | Thoi gian chay trung binh cho moi record, tinh bang mili-giay. Latency cang cao thi agent chay cang cham. |
| Delta | Chenh lech giua Reflexion va ReAct, tinh theo cong thuc `Reflexion - ReAct`. |

## Nhan Xet So Sanh

Trong ket qua hien tai, ReAct va Reflexion deu dat `EM = 1.0`, tuc la ca hai deu tra loi dung 100% tren dataset 100 cau hoi. Tuy nhien, Reflexion ton nhieu chi phi hon:

- Reflexion dung trung binh nhieu hon `120 tokens` moi record.
- Reflexion cham hon trung binh `90 ms` moi record.
- Do EM khong tang, Reflexion chua tao ra loi ich chat luong tren benchmark mock nay, nhung co chi phi token va latency cao hon.

Ly do chinh la benchmark hien tai dang o mode mock, voi nhieu cau hoi duoc tra ve dung ngay tu lan dau. Khi chay LLM that hoac golden test set kho hon, Reflexion co the huu ich hon neu attempt dau tien sai va reflection giup sua loi.

## Bang Uoc Tinh Cost Va Running Time

| Agent | Total tokens | Avg tokens | Total running time (ms) | Avg running time (ms) | Estimated cost |
|---|---:|---:|---:|---:|---:|
| ReAct | 38,500 | 385 | 20,000 | 200 | $0.0231 |
| Reflexion | 50,500 | 505 | 29,000 | 290 | $0.0303 |

## Cach Tinh Cost

Cong thuc:

```text
estimated_cost = total_tokens / 1000 * MODEL_COST_PER_1K_TOKENS
```

Voi gia uoc tinh:

```text
MODEL_COST_PER_1K_TOKENS = 0.0006 USD
```

Tinh cho ReAct:

```text
38,500 / 1000 * 0.0006 = 0.0231 USD
```

Tinh cho Reflexion:

```text
50,500 / 1000 * 0.0006 = 0.0303 USD
```

## Ket Luan

Tren benchmark hien tai, Reflexion khong cai thien EM so voi ReAct vi ca hai deu dat 100% do dung. Tuy nhien, Reflexion co chi phi cao hon:

- Token cao hon khoang 31.17%.
- Running time cao hon 45%.
- Estimated cost cao hon tu `$0.0231` len `$0.0303`.

Neu dung golden test set kho hon, bang nay se co y nghia hon: ta se xem Reflexion co tang EM du nhieu de bu lai chi phi token va running time hay khong.
