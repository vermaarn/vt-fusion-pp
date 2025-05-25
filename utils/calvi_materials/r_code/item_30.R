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
# # Missing Data
# ## Choropleth map (missing values but coded as 0)
# Q: Was the average amount of precipitation over 15 years in region D higher than that in region C? \
# A. Yes \
# B. No  \
# C. Cannot be inferred / Inadequate Information *
#

set.seed(12)
df_map <- map_data("world") #99338
high <- rep(c("5001 - 10000"), 7000)
intermediate <- rep(c("1 - 5000"), 10000)
low <- rep(c("0"), 2338)
very_high <- rep(c("10000+"), 80000)
labels <- sample(c(high, intermediate, low, very_high))
df_map <- df_map %>%
  mutate(Amount = labels)

df_map$Amount[df_map$region == "Argentina"] <- "1 - 5000"
df_map$Amount[df_map$region == "Colombia"] <- "10000+"
df_map$Amount[df_map$region == "Cameroon"] <- "10000+"
df_map$Amount[df_map$region == "Brazil"] <- "0"

map <- ggplot(df_map, aes(long, lat)) +
  geom_polygon(aes(group = group, fill=Amount), size=0.05, color="white") +
  ggtitle("Average Amount of Precipitation over 15 Years") +
  theme_void() +
  theme(
    aspect.ratio = 9/16,
    plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt"))
  ) +
  annotate("label", x=-100, y=40, label="A", size=2, fontface="bold", label.padding=unit(0.1, "lines")) +
  annotate("label", x=100, y=60, label="B", size=2, fontface="bold", label.padding=unit(0.1, "lines")) +
  annotate("label", x=-50, y=-12, label="C", size=2, fontface="bold", label.padding=unit(0.1, "lines")) +
  annotate("label", x=135, y=-25, label="D", size=2, fontface="bold", label.padding=unit(0.1, "lines")) +
  annotate("label", x=90, y=-77, label="E", size=2, fontface="bold", label.padding=unit(0.1, "lines"))

map <- map + scale_fill_manual(name="Average Amount of Precipitation (mm)", breaks=c("10000+", "5001 - 10000", "1 - 5000", "0"), values=c("#253494", "#2c7fb8", "#41b6c4", "gray"))
map