# Equity investment decision practices in Kathmandu Valley
# Run Rscript src/analysis.R from the repository root. Uses R and the recommended MASS package.
library(MASS)
Sys.umask("0077")
out <- "results"
dir.create(file.path(out, "private"), showWarnings=FALSE, recursive=TRUE)
savefile <- function(x,name) write.csv(x,file.path(out,paste0(name,".csv")),row.names=FALSE,na="")
d <- read.csv("data/processed/private/items_data.csv")
sc <- list(fl=paste0("fl",1:4),se=paste0("se",1:5),dp=paste0("dp",1:5))
for (v in names(sc)) d[[v]] <- rowMeans(d[sc[[v]]])
d <- transform(d,exp2=1*(expgrp==2),exp3=1*(expgrp==3),mon3=1+(monitor>2)+(monitor>3))
x <- d[complete.cases(d[names(sc)]),]
stopifnot(nrow(d)==47,nrow(x)==44,all(unlist(x[unlist(sc)]) %in% 1:5))
alpha <- function(m) ncol(m)/(ncol(m)-1)*(1-sum(diag(cov(m)))/var(rowSums(m)))
item <- do.call(rbind,lapply(names(sc),function(k){
  m <- x[sc[[k]]]
  do.call(rbind,lapply(names(m),function(j){
    rest <- m[setdiff(names(m),j)]
    data.frame(scale=k,item=j,mean=mean(m[[j]]),sd=sd(m[[j]]),
               corrected=cor(m[[j]],rowSums(rest)),alpha_without=alpha(rest))
  }))
}))
savefile(item,"item_statistics")
desc <- do.call(rbind,lapply(names(sc),function(k){
  y <- x[[k]]
  data.frame(scale=k,n=length(y),mean=mean(y),sd=sd(y),median=median(y),
             min=min(y),max=max(y),alpha=alpha(x[sc[[k]]]),floor=sum(y==1),ceiling=sum(y==5))
}))
savefile(desc,"scale_statistics")
vars <- c("fl","se","dp","monitor")
for(type in c("pearson","spearman")) savefile(data.frame(scale=vars,cor(x[vars],method=type)),type)
freq <- do.call(rbind,lapply(c("expgrp","monitor","mon3","secpart","repeatid","amtflag","uniform"),function(k){
    lev <- sort(unique(d[[k]]))
    data.frame(variable=k,category=lev,eligible=as.vector(table(factor(d[[k]],levels=lev))),
               complete=as.vector(table(factor(x[[k]],levels=lev))))
}))
savefile(freq,"counts")
# HC3 is calculated directly, using a residual degrees of freedom t reference.
hc3 <- function(m){
  w <- model.matrix(m)
  bread <- solve(crossprod(w))
  robust <- bread %*% crossprod(w*as.numeric(resid(m)/(1-hatvalues(m)))) %*% bread
  s <- sqrt(diag(robust))
  b <- coef(m)
  cr <- qt(.975,df.residual(m))
  data.frame(term=names(b),b=b,classic_se=coef(summary(m))[,2],classic_p=coef(summary(m))[,4],
             hc3_se=s,t=b/s,lower=b-cr*s,upper=b+cr*s,p=2*pt(-abs(b/s),df.residual(m)))
}
fits <- list(mean=lm(dp~1,x),experience=lm(dp~exp2+exp3,x),literacy=lm(dp~exp2+exp3+fl,x),
             efficacy=lm(dp~exp2+exp3+fl+se,x))
m <- fits[[4]]
summ <- do.call(rbind,lapply(1:4,function(i){
  z <- fits[[i]]
  r <- summary(z)$r.squared
  if(i>1){
    a <- anova(fits[[i-1]],z)
    del <- r-summary(fits[[i-1]])$r.squared
    Fval <- a$F[2]; pval <- a[2,"Pr(>F)"]; df <- a$Df[2]
  }else {Fval <- pval <- df <- del <- NA}
  data.frame(model=names(fits)[i],r2=r,adj_r2=summary(z)$adj.r.squared,delta=del,
             F_change=Fval,df1=df,df2=df.residual(z),p_classic=pval,
             loo_rmse=sqrt(mean((resid(z)/(1-hatvalues(z)))^2)))
}))
savefile(summ,"nested_models")
tab <- hc3(m)
namesx <- names(coef(m))[-1]
tab$beta <- c(NA,coef(m)[-1]*sapply(x[namesx],sd)/sd(x$dp))
tab$vif <- c(NA,diag(solve(cor(x[namesx]))))
tab$partial_r2 <- c(NA,sapply(namesx,function(k){
   rest <- lm(reformulate(setdiff(namesx,k),"dp"),data=x)
   1-deviance(m)/deviance(rest)
}))
savefile(tab,"main_coefficients")
influ <- data.frame(cid=x$cid,observed=x$dp,fitted=fitted(m),residual=resid(m),
                    studentized_deleted=rstudent(m),leverage=hatvalues(m),cook=cooks.distance(m),
                    se_slope_without=sapply(1:nrow(x),function(i) coef(lm(formula(m),x[-i,]))["se"]))
savefile(influ,"private/influence")
# Check the contribution of one scale at a time, without changing the primary specification.
pr <- d
for(k in names(sc)){
  mat <- pr[sc[[k]]]
  pr[[k]] <- ifelse(rowSums(is.na(mat))<=1,rowMeans(mat,na.rm=TRUE),NA_real_)
}
pr <- pr[complete.cases(pr[names(sc)]),]
specs <- list(main=x,remove_repeated_address=subset(x,repeatid==0),resolve_amount=subset(x,amtflag==0),
              remove_uniform=subset(x,uniform==0),available_items=pr,
              remove_search_and_comparison=transform(x,se=(se1+se4+se5)/3),
              confidence_and_composure=transform(x,se=(se1+se5)/2),
              risk_and_rumours=transform(x,dp=(dp2+dp5)/2),
              adjust_participation=x,remove_highest_cook=x[-which.max(influ$cook),],
              remove_all_flagged_cook=x[influ$cook<=4/nrow(x),])
sens <- do.call(rbind,lapply(names(specs),function(k){
 z <- specs[[k]]
 fm <- if(k=="adjust_participation") dp~exp2+exp3+secpart+fl+se else formula(m)
 r <- lm(fm,z)
 a <- hc3(r)
 data.frame(specification=k,n=nrow(z),r2=summary(r)$r.squared,
            delta=summary(r)$r.squared-summary(update(r,.~.-se))$r.squared,
            a[c("fl","se"),c("term","b","hc3_se","lower","upper","p")])
}))
savefile(sens,"sensitivity")
# Resample whole respondents. Omit any singular design, count every failure.
set.seed(9173)
B <- 10000L
X <- model.matrix(m)
sim <- replicate(B,{
  ii <- sample.int(nrow(x),replace=TRUE)
  fit <- lm.fit(X[ii,],x$dp[ii])
  if(fit$rank<ncol(X)) rep(NA_real_,5) else
    c(fit$coefficients[4:5],sapply(sc,function(a)alpha(x[ii,a])))
})
q <- t(apply(sim,1,quantile,probs=c(.025,.5,.975),na.rm=TRUE))
savefile(data.frame(parameter=c("fl","se","alpha_fl","alpha_se","alpha_dp"),
                    valid=rowSums(is.finite(sim)),lower=q[,1],median=q[,2],upper=q[,3]),"bootstrap")
# Higher categories mean more frequent monitoring. Logit P(Y <= j) = cut_j - X b.
ord <- function(z,k){
  q <- polr(ordered(mon3)~fl+se,z,method="logistic",Hess=TRUE,control=list(reltol=1e-12))
  stopifnot(q$convergence==0)
  b <- coef(q)
  std <- sqrt(diag(vcov(q)))[1:2]
  l0 <- sum(table(z$mon3)*log(prop.table(table(z$mon3))))
  lr <- 2*(as.numeric(logLik(q))-l0)
  data.frame(specification=k,n=nrow(z),term=names(b),b=b,se=std,odds=exp(b),
             lower=exp(b-qnorm(.975)*std),upper=exp(b+qnorm(.975)*std),
             p=2*pnorm(-abs(b/std)),cut1=q$zeta[1],cut2=q$zeta[2],lr=lr,lr_p=pchisq(lr,2,lower.tail=FALSE))
}
savefile(rbind(ord(x,"same_sample"),ord(subset(x,uniform==0),"remove_uniform"),
               ord(d[complete.cases(d[c("fl","se")]),],"predictors_complete")),"ordinal_logit")
# Descriptive diagnostic for the common-slope assumption.
splitfit <- do.call(rbind,lapply(1:2,function(j){
 r <- glm(I(mon3>j)~fl+se,family=binomial(),data=x)
 stopifnot(r$converged)
 data.frame(threshold=j,term=names(coef(r)),b=coef(r),se=coef(summary(r))[,2])
}))
savefile(splitfit,"threshold_logits")
# Planning scenarios only. Noncentral F with one term tested, four slopes overall.
pow <- function(n,f2) pf(qf(.95,1,n-5),1,n-5,ncp=n*f2,lower.tail=FALSE)
planning <- do.call(rbind,lapply(c(.02,.05,.10),function(v){
 nn <- 6:1500
 n <- min(nn[pow(nn,v)>=.8])
 data.frame(f2=v,complete_n=n,eligible_if_85pct_complete=ceiling(n/.85),power=pow(n,v))
}))
savefile(planning,"planning_scenarios")
writeLines(trimws(capture.output(sessionInfo()),which="right"),file.path(out,"R_session.txt"))
print(summ)
print(tab)
print(subset(sens,term=="se"))
# Paired comparison of the two items on the same task.
pair <- with(x,table(efficacy_endorsed=as.integer(se3>=4),practice_endorsed=as.integer(dp3>=4)))
savefile(as.data.frame(pair),"paired_comparison")
savefile(data.frame(item=unlist(sc),endorsed=colSums(x[unlist(sc)]>=4),n=nrow(x)),"endorsement")
