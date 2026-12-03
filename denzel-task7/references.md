# References — what we cite and what each source is used for

> **Why this file exists:** Every claim in this branch should be traceable. Sources are grouped by purpose; each has a one-line note on how we use it. The list includes the references from the N-CMAPSS paper that Denzel collected, plus additional sources for the business case and methods.
>
> Style: author–year (adapt to the citation style the course requires).

---

## 1. Dataset and its generation (core)

| # | Reference | Used for |
|---|---|---|
| D1 | Arias Chao, M., Kulkarni, C., Goebel, K., Fink, O. (2021). Aircraft Engine Run-to-Failure Dataset under Real Flight Conditions for Prognostics and Diagnostics. *Data*, 6(1), 5. https://doi.org/10.3390/data6010005 | Dataset description, non-linear system model (Eq. 1), flight classes, degradation model, technical validation, flight-profile-dependent onset (§3.4.3), NASA score (Eq. 8), CC0 licence, limitations |
| D2 | Arias Chao, M., Kulkarni, C., Goebel, K., Fink, O. (2020). *Aircraft engine run-to-failure data set under real flight conditions* (dataset documentation preprint, 20 April 2020). NASA NTRS 20205001125. https://ntrs.nasa.gov/citations/20205001125 | Variable lists, DS02 failure modes |
| D3 | NASA Ames Prognostics Center of Excellence. *PCoE Data Set Repository* — entry 17, "Turbofan Engine Degradation Simulation-2". https://www.nasa.gov/intelligent-systems-division/discovery-and-systems-health/pcoe/pcoe-data-set-repository/ | Official data source / access |
| D4 | Saxena, A., Goebel, K., Simon, D., Eklund, N. (2008). Damage propagation modeling for aircraft engine run-to-failure simulation. *Proc. Int. Conf. on Prognostics and Health Management*, Denver, 1–9. | Original C-MAPSS dataset, damage model, NASA scoring function |
| D5 | Saxena, A., Goebel, K. (2008). *PHM08 Challenge Data Set.* NASA Ames Prognostics Data Repository. | History of the benchmark |
| D6 | Frederick, D.K., DeCastro, J.A., Litt, J.S. (2007). *User's Guide for the Commercial Modular Aero-Propulsion System Simulation (C-MAPSS).* NASA Technical Report. | The engine simulator itself |
| D7 | DASHlink — Flight Data for Tail 687 (2012). NASA. https://c3.nasa.gov/dashlink/resources/664/ | Real flight conditions used as simulator input |
| D8 | Arias Chao, M., Kulkarni, C., Goebel, K., Fink, O. (2021). *PHM Society Data Challenge 2021* (challenge description). PHM Society. https://data.phmsociety.org/wp-content/uploads/sites/9/2021/08/2021_Data_Challenge.pdf | Challenge metric: 0.5·RMSE + 0.5·NASA score; benchmark context |
| D9 | Kobayashi, T., Simon, D.L. (2005). Evaluation of an enhanced bank of Kalman filters for in-flight aircraft engine sensor fault diagnostics. *J. Eng. Gas Turbines Power*, 127, 497–504. | Justification of sensor noise level (via D1) |
| D10 | Borguet, S., Léonard, O. (2008). A generalised likelihood ratio test for adaptive gas turbine health monitoring. *ASME Turbo Expo 2008.* | Sensor noise level (via D1) |

## 2. Prognostics, PHM and maintenance theory

| # | Reference | Used for |
|---|---|---|
| P1 | Goebel, K., Daigle, M., Saxena, A., Roychoudhury, I., Sankararaman, S. (2017). *Prognostics: The Science of Making Predictions.* CreateSpace. | Definition of prognostics / RUL |
| P2 | Lei, Y., Li, N., Guo, L., Li, N., Yan, T., Lin, J. (2018). Machinery health prognostics: A systematic review from data acquisition to RUL prediction. *Mech. Syst. Signal Process.*, 104, 799–834. | Overview of RUL methods; maintenance strategies |
| P3 | Jardine, A.K.S., Lin, D., Banjevic, D. (2006). A review on machinery diagnostics and prognostics implementing condition-based maintenance. *Mech. Syst. Signal Process.*, 20(7), 1483–1510. | Reactive vs preventive vs condition-based maintenance |
| P4 | Fink, O., Wang, Q., Svensén, M., Dersin, P., Lee, W.J., Ducoffe, M. (2020). Potential, challenges and future directions for deep learning in PHM applications. *Eng. Appl. Artif. Intell.*, 92, 103678. | Why ML/DL for PHM; challenges (data scarcity) |
| P5 | Eker, Ö.F., Camci, F., Jennions, I.K. (2012). Major challenges in prognostics: Study on benchmarking prognostic datasets. *PHM Society European Conf.*, Dresden. | Why benchmark datasets matter / their limits |
| P6 | Saxena, A., Celaya, J., Balaban, E., Goebel, K., Saha, B., Saha, S., Schwabacher, M. (2008b). Metrics for evaluating performance of prognostic techniques. *Proc. Int. Conf. on PHM.* | α-λ style prognostic metrics |
| P7 | Willard, J., Jia, X., Xu, S., Steinbach, M., Kumar, V. (2020). Integrating physics-based modeling with machine learning: A survey. arXiv:2003.04919. | Outlook: physics-informed ML |
| P8 | Arias Chao, M., Kulkarni, C., Goebel, K., Fink, O. (2022). Fusing physics-based and deep learning models for prognostics. *Reliab. Eng. Syst. Saf.*, 217, 107961. https://doi.org/10.1016/j.ress.2021.107961 (preprint arXiv:2003.00732) | Hybrid models on DS02 (future work) |
| P9 | Booyse, W., Wilke, D.N., Heyns, S. (2020). Deep digital twins for detection, diagnostics and prognostics. *Mech. Syst. Signal Process.*, 140, 106612. | Context: digital twins |

## 3. RUL modelling literature (models considered in Task 7)

| # | Reference | Used for |
|---|---|---|
| M1 | Breiman, L. (2001). Random forests. *Machine Learning*, 45(1), 5–32. | Random Forest |
| M2 | Friedman, J.H. (2001). Greedy function approximation: A gradient boosting machine. *Annals of Statistics*, 29(5), 1189–1232. | Gradient boosting |
| M3 | Hoerl, A.E., Kennard, R.W. (1970). Ridge regression: Biased estimation for nonorthogonal problems. *Technometrics*, 12(1), 55–67. | Ridge regression |
| M4 | Pedregosa, F. et al. (2011). Scikit-learn: Machine learning in Python. *JMLR*, 12, 2825–2830. | Implementation library |
| M5 | Heimes, F.O. (2008). Recurrent neural networks for remaining useful life estimation. *Proc. Int. Conf. on PHM.* | Piecewise-linear (capped) RUL target |
| M6 | Hu, C., Youn, B.D., Wang, P., Yoon, J.T. (2012). Ensemble of data-driven prognostic algorithms for robust prediction of RUL. *Reliab. Eng. Syst. Saf.*, 103, 120–135. | Ensembles for RUL |
| M7 | Li, X., Ding, Q., Sun, J.Q. (2018). RUL estimation in prognostics using deep convolution neural networks. *Reliab. Eng. Syst. Saf.*, 172, 1–11. | CNN on C-MAPSS (not chosen) |
| M8 | Yang, H., Zhao, F., Jiang, G., Sun, Z., Mei, X. (2019). A novel deep learning approach for machinery prognostics based on time windows. *Appl. Sci.*, 9(22), 4813. https://doi.org/10.3390/app9224813 | Time-window CNN |
| M9 | de Oliveira da Costa, P.R., Akcay, A., Zhang, Y., Kaymak, U. (2019). Attention and LSTM network for RUL predictions of turbofan engine degradation. *Int. J. Progn. Health Manag.*, 10(4). | LSTM / attention |
| M10 | da Costa, P.R.d.O., Akcay, A., Zhang, Y., Kaymak, U. (2020). RUL prediction via deep domain adaptation. *Reliab. Eng. Syst. Saf.*, 195, 106682. | Transfer between operating conditions |
| M11 | Listou Ellefsen, A., Bjørlykhaug, E., Æsøy, V., Ushakov, S., Zhang, H. (2019). RUL predictions for turbofan engine degradation using semi-supervised deep architecture. *Reliab. Eng. Syst. Saf.*, 183, 240–251. | Semi-supervised DL |
| M12 | Ji, S., Han, X., Hou, Y., Song, Y., Du, Q. (2020). Remaining useful life prediction of airplane engine based on PCA–BLSTM. *Sensors*, 20(16), 4537. https://doi.org/10.3390/s20164537 | PCA + BiLSTM |
| M13 | Shi, Z., Chehade, A. (2021). A dual-LSTM framework combining change point detection and RUL prediction. *Reliab. Eng. Syst. Saf.*, 205, 107257. | Change point (onset) + RUL — links to flight-profile onset |
| M14 | Wu, J., Hu, K., Cheng, Y., Zhu, H., Shao, X., Wang, Y. (2020). Data-driven RUL prediction via multiple sensor signals and deep LSTM. *ISA Trans.*, 97, 241–250. | LSTM |
| M15 | Xia, T., Song, Y., Zheng, Y., Pan, E., Xi, L. (2020). An ensemble framework based on convolutional bi-directional LSTM with multiple time windows for RUL estimation. *Comput. Ind.*, 115, 103182. | Hybrid DL |
| M16 | Zhao, C., Huang, X., Li, Y., Yousaf Iqbal, M. (2020). A double-channel hybrid deep neural network based on CNN and BiLSTM for RUL prediction. *Sensors*, 20(24), 7109. https://doi.org/10.3390/s20247109 | Hybrid DL |
| M17 | Xie, Z., Du, S., Lv, J., Deng, Y., Jia, S. (2021). A hybrid prognostics deep learning model for remaining useful life prediction. *Electronics*, 10(1), 39. https://doi.org/10.3390/electronics10010039 | Hybrid DL |
| M18 | Zhang, C., Lim, P., Qin, A.K., Tan, K.C. (2016). Multiobjective deep belief networks ensemble for RUL estimation in prognostics. *IEEE TNNLS*, 28, 2306–2318. | DL ensembles |
| M19 | Solís-Martín, D., Galán-Páez, J., Borrego-Díaz, J. (2021). A stacked deep convolutional neural network to predict the RUL of a turbofan engine. *Annual Conf. of the PHM Society 2021* (3rd place, 2021 PHM Conference Data Challenge). arXiv:2111.12689 | N-CMAPSS state of the art; challenge metric |
| M20 | Tian, Y., Arias Chao, M., Kulkarni, C., Goebel, K., Fink, O. (2022). Real-time model calibration with deep reinforcement learning. *Mech. Syst. Signal Process.* https://doi.org/10.1016/j.ymssp.2021.108284 (preprint arXiv:2006.04001) | Use of DS01 (via D1) |

## 4. Business case, aviation maintenance economics

| # | Reference | Used for |
|---|---|---|
| B1 | IATA (2026). *Maintenance Cost data eXchange (MCX) — Executive Report, FY2024 Data* (public version, January 2026). https://www.iata.org/contentassets/8437020db31a4717b70677d9b06b1a45/fy2024-mcx-report_public.pdf | Global MRO spend ≈ USD 104 bn (2024), ≈ 11.5 % of airline operating cost; engine maintenance ≈ 50 % of MRO spend (pp. 12, 19–20); >1,100 aircraft under 10 years old in storage, with record groundings linked to engine and spare-parts problems (p. 19) |
| B2 | Air Cargo Week (2025). *The real cost of AOG.* https://aircargoweek.com/the-real-cost-of-aog/ | Unplanned removals ≈ 30–50 % more expensive than planned |
| B3 | Air Cargo Week (20 Mar 2026). *The true cost of engine maintenance.* https://aircargoweek.com/the-true-cost-of-engine-maintenance/ | Shop-visit cost ranges (narrow-body vs wide-body, excl. LLPs) |
| B4 | Singh, R.K. (14 Aug 2026). *Airlines get grounded jets flying again, but engine bills linger.* Reuters, via BNN Bloomberg. https://www.bnnbloomberg.ca/business/company-news/2026/08/14/airlines-get-grounded-jets-flying-again-but-engine-bills-linger/ | JetBlue reports some Pratt & Whitney engines take 200–300 days per shop visit; replacement-engine leases; rising engine maintenance spend |
| B5 | Boeing Global Services. *Engine Fleet Planning and Costing (EFPAC)* product information. services.boeing.com | Industry practice: shop-visit planning, stub-life analysis (vendor claims treated as context only) |
| B6 | Spiegel, S., Mueller, F., Weismann, D., Bird, J. (2018). Cost-sensitive learning for predictive maintenance. arXiv:1809.10979. | Select models by business cost, not generic accuracy |
| B7 | Leeham News (2017). *Bjorn's Corner: Aircraft engine maintenance, Part 1.* | Background: performance restoration vs LLP shop visits |

## 5. Method (process)

| # | Reference | Used for |
|---|---|---|
| C1 | Chapman, P., Clinton, J., Kerber, R., Khabaza, T., Reinartz, T., Shearer, C., Wirth, R. (2000). *CRISP-DM 1.0: Step-by-step data mining guide.* CRISP-DM Consortium / SPSS. | CRISP-DM phases, tasks, outputs |
| C2 | Wirth, R., Hipp, J. (2000). CRISP-DM: Towards a standard process model for data mining. *Proc. 4th Int. Conf. Practical Applications of Knowledge Discovery and Data Mining*, 29–39. | CRISP-DM background |
| C3 | Shearer, C. (2000). The CRISP-DM model: the new blueprint for data mining. *J. Data Warehousing*, 5(4), 13–22. | CRISP-DM background |

## 6. Course documents

| # | Reference | Used for |
|---|---|---|
| H1 | Frey-Luxemburger, M. (2026). *IBS6 Industrial Analytics — Project Tasks* (file V9.0, internal heading V12.0, 26 Nov 2026), HFU. | Task requirements and deliverables (earlier files V3.0/V4.0/V6.0 carry the same internal heading). |

---
*Web sources accessed 26 Nov 2026; references, links and figures re-checked 3 Dec 2026 (corrections: D2, D3, D8, P8, M8, M9, M12, M16, M17, M19, M20, B1–B4). Vendor and trade-press figures are used only as orders of magnitude for labelled scenarios.*
