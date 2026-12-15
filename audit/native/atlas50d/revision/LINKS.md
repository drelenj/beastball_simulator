# Decision and result linkage

One row per game. Motor counts cover throws, shots and handoffs at a live carrier menu. No result means the port did not resolve a command for that intent. The join leaves unknowns empty.

| Config | Seed | Decisions | Players | Distinct active play IDs | Carrier menus | Transfer and shot commands | Joined to event |
|---|---|---|---|---|---|---|---|
| PC7 | 1 | 255053 | 40 | 187 | 6187 | handoff_complete 24, interrupted 4, rejected_out_of_reach 3, released 280 | 304 |
| PC7 | 2 | 255792 | 40 | 190 | 6277 | handoff_complete 22, interrupted 2, rejected_jet_stride 1, rejected_out_of_reach 8, released 316 | 338 |
| PC7 | 3 | 263351 | 40 | 199 | 5920 | handoff_complete 24, rejected_jet_stride 2, rejected_out_of_reach 3, released 349 | 373 |
| PC7 | 4 | 257334 | 40 | 185 | 6118 | handoff_complete 21, interrupted 5, rejected_geometry 1, rejected_jet_stride 4, rejected_out_of_reach 3, released 318 | 339 |
| PC8 | 1 | 281886 | 40 | 95 | 4379 | handoff_complete 136, interrupted 10, rejected_geometry 1, rejected_out_of_reach 19, released 640 | 776 |
| PC8 | 2 | 282969 | 40 | 89 | 4373 | handoff_complete 144, interrupted 6, rejected_geometry 5, rejected_out_of_reach 19, released 640, unknown 1 | 784 |
| PC8 | 3 | 277054 | 40 | 103 | 4576 | handoff_complete 142, interrupted 9, rejected_geometry 4, rejected_out_of_reach 16, released 623 | 765 |
| PC8 | 4 | 277163 | 40 | 103 | 4405 | handoff_complete 136, interrupted 14, rejected_geometry 3, rejected_out_of_reach 16, released 637, unknown 2 | 773 |
| EB7 | 1 | 276057 | 40 | 93 | 4191 | handoff_complete 128, interrupted 9, rejected_geometry 1, rejected_out_of_reach 13, released 640, unknown 1 | 768 |
| EB7 | 2 | 288015 | 40 | 104 | 4418 | handoff_complete 158, interrupted 8, rejected_geometry 7, rejected_out_of_reach 17, released 694 | 852 |
