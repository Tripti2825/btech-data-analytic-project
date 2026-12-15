# B.Tech 2nd Year Data Analytics Projects (Retail & E-Commerce)

This workspace contains **3 complete, independent Data Analytics projects** following the end-to-end workflow (**P1 Choose & Define -> P2 Synopsis -> P3 SRS -> P4 Synthetic Dataset -> P5 Data Dictionary -> Cleaning & Quality Audit -> Python + Oracle SQL Analysis & Verification -> Charts & Interactive Streamlit Dashboards -> DOCX/PDF Reports & Demo Videos**).

## Projects Included

| # | Topic | Folder | Separate Report (DOCX & PDF) | Separate Demo Video |
| :-: | :--- | :--- | :--- | :--- |
| **1** | **Customer Segmentation using RFM** *(Topic 2)* | [`project_1_customer_segmentation_rfm`](./project_1_customer_segmentation_rfm) | `RFM_Customer_Segmentation_Report.docx` / `.pdf` | `RFM_Customer_Segmentation_Demo.mp4` |
| **2** | **Market Basket Analysis** *(Topic 3)* | [`project_2_market_basket_analysis`](./project_2_market_basket_analysis) | `Market_Basket_Analysis_Report.docx` / `.pdf` | `Market_Basket_Analysis_Demo.mp4` |
| **3** | **Product Returns and Refund Analysis** *(Topic 4)* | [`project_3_product_returns_refund_analysis`](./project_3_product_returns_refund_analysis) | `Product_Returns_Refund_Analysis_Report.docx` / `.pdf` | `Product_Returns_Refund_Analysis_Demo.mp4` |

## Verification Highlights
- **Project 1 (RFM):** All valid customers assigned to **5 non-empty segments**, **100% SQL `NTILE(5)` vs. Python parity**, and **20 / 20 sample customers** independently recomputed by hand with exact match.
- **Project 2 (Market Basket Analysis):** **Top 10 item pairs** ranked by Support, Confidence, and Lift; **100% SQL self-join vs. Python pair count agreement**; single-item baskets, rare items, and duplicate basket lines handled.
- **Project 3 (Product Returns & Refunds):** Product/category return rates & **Top 5 return reasons** verified **100% SQL vs. Python**, **5 / 5 sample products** verified manually, and **orphan return rows**, partial returns, and repeated returns isolated and reported.
