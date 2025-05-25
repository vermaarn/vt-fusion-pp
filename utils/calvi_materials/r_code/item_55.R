# imports
library(tidyverse)
library(ggplot2)
library(usmap)
library(ggh4x)
library(cowplot)
library(colorspace)
library(colorblindr)
library(plotly)

# Parameters of Visualizations
map_asp_ratio <- 11/16
bar_asp_ratio <- 16/16
line_asp_ratio <- 10/16
scatter_asp_ratio <- 9/16
x_label_size <- 12
y_label_size <- 12
month_labels <- c("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
week_labels <- c("Mon","Tue","Wed","Thu","Fri","Sat","Sun")


#
#
#
# # Stacked Bar Chart
# ## Problem 1
# Q: Which of the following statements is true about the customers at the three bike shops? \
# A: The number of customers at shop C decreased from Jul 01 to Jul 03. \
# B: On Jul 02, shop B had more customers than A and C combined. * \
# C: The number of customers at shop A increased from Jul 01 to Jul 03. \
# D: None of the above.
#

set.seed(123)
dates <- seq(as.Date("2002-07-01"), as.Date("2002-07-03"), by="days")
df_A <- data.frame(x=dates, y=sample(seq(from=10, to=20, by=1), size=3, replace=TRUE), Shop=rep(c("A"), 3))
df_B <- data.frame(x=dates, y=sample(seq(from=20, to=25, by=1), size=3, replace=TRUE), Shop=rep(c("B"), 3))
df_C <- data.frame(x=dates, y=sample(seq(from=5, to=12, by=1), size=3, replace=TRUE), Shop=rep(c("C"), 3))

df_A$y[2] <- 10
df_stacked_bar <- rbind(df_A, df_B, df_C)

stacked_bar_chart <- ggplot(df_stacked_bar, aes(x=x, y=y, fill=Shop)) +
  geom_bar(position = "stack", stat = "identity", color="black") +
  ylab("Number of Customers") +
  ggtitle("Customers at Three Bike Shops in Three Days in City Z") +
  coord_cartesian(ylim=c(0,60), expand = FALSE) +
  theme_classic() +
  theme(axis.title.x=element_blank(),
        aspect.ratio = bar_asp_ratio,
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")),
        legend.position = "none") +
  scale_fill_manual(name="Bike Shops", values=c("#8856a7", "#e0ecf4", "#9ebcda")) +
  annotate("label", x=as.Date("2002-07-01"), y = 5, label="C", fontface="bold") +
  annotate("label", x=as.Date("2002-07-01"), y = 20, label="B", fontface="bold") +
  annotate("label", x=as.Date("2002-07-01"), y = 36, label="A", fontface="bold")
stacked_bar_chart