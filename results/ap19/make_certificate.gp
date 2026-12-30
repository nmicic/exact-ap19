\\ Generate a compact certificate for the exact AP19. Requires PARI/GP.
\\ gp -q -f make_certificate.gp > certificate.txt
p=3159249467691543593;
d=9699690;
seen=Map();
prove(n)={
  my(v,t);
  if(n==2 || mapisdefined(seen,n),return());
  if(!isprime(n),error("nonprime member"));
  v=Vec(factor(n-1)[,1]);
  for(i=1,#v,prove(v[i]));
  t=lift(znprimroot(n));
  print(n," ",t," ",v);
  mapput(seen,n,1);
}
for(j=0,18,prove(p+j*d))
quit
