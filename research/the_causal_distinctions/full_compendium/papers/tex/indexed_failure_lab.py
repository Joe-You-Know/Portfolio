#!/usr/bin/env python3
"""Exponent-indexed failure products for modular discrete logs.

For an exponent interval [lo, hi), define
    H(t,z) = product_{j=lo}^{hi-1}(d**j - z*t**j) (mod p).

The function indexed_summary computes (H, dH/dz, dH/dt) at (t,z)=(1,h)
using formal polynomial derivatives (finite algebra; no analytic limits).
If p is prime and exactly one j in the interval satisfies d**j == h (mod p),
    j == (dH/dt) * inverse(h * dH/dz) (mod p).
This encodes position but takes O(hi-lo) modular steps, not a fast DLP.

Usage:
    python indexed_failure_lab.py --p 101 --d 2 --h 55 --hi 100
    python indexed_failure_lab.py --p 60539 --d 2 --x 48017 --hi 60538
"""
from __future__ import annotations
import argparse
import random
import math


def indexed_summary(d: int, h: int, p: int, lo: int, hi: int) -> tuple[int, int, int]:
    """Return (product, derivative_z, derivative_t) mod p in O(hi-lo), O(1) memory."""
    if not (1 < p and 0 <= lo <= hi):
        raise ValueError('Require modulus>1 and 0<=lo<=hi')
    d, h = d % p, h % p
    power = pow(d, lo, p)
    product, dz, dt = 1, 0, 0
    for j in range(lo, hi):
        factor = (power - h) % p
        # Product rule for adjoining the j-th indexed failure factor.
        dt = (dt * factor - product * j * h) % p
        dz = (dz * factor - product) % p
        product = product * factor % p
        power = power * d % p
    return product, dz, dt


def merge(left: tuple[int,int,int], right: tuple[int,int,int], p: int) -> tuple[int,int,int]:
    """Composition rule for adjacent blocks using globally indexed exponents."""
    a, az, at = left
    b, bz, bt = right
    return (a*b % p, (az*b + a*bz) % p, (at*b + a*bt) % p)


def extract_index(summary: tuple[int,int,int], h: int, p: int) -> int | None:
    """Recover unique index modulo p; None if no unique simple root is present."""
    value, dz, dt = summary
    denom = h*dz % p
    if value != 0 or math.gcd(denom, p) != 1:
        return None
    return dt*pow(denom, -1, p) % p


def weighted_root_multiplicity(d: int, h: int, p: int, lo: int, hi: int) -> tuple[int, int]:
    """Diagnostic for W(z)=product_j(d^j-z)^(j+1).

    Returns (order of its zero at z=h, nonzero leading Taylor coefficient).
    This scans all factors, so it is NOT a new discrete-log solver.
    Requires all non-root factors to be units modulo p (e.g. prime p).
    """
    multiplicity=0
    coeff=1
    power=pow(d,lo,p)
    for j in range(lo,hi):
        f=(power-h)%p
        if f==0:
            multiplicity+=j+1
        else:
            coeff=coeff*pow(f,j+1,p)%p
        power=power*d%p
    return multiplicity, coeff*((-1)**multiplicity)%p


def exponent_multiply(d: int, h: int, p: int, a: int, b: int) -> tuple[int,int]:
    """Show how failure at exponent a propagates to exponent a*b."""
    if a < 0 or b < 0:
        raise ValueError('Exponents must be nonnegative')
    delta_a = (pow(d,a,p)-h) % p
    delta_ab = (pow(delta_a+h,b,p)-h) % p
    assert delta_ab == (pow(d,a*b,p)-h) % p
    return delta_a, delta_ab


def multiplicative_order(d: int, p: int) -> int:
    if math.gcd(d,p)!=1:
        raise ValueError('d must be invertible')
    z=1
    for i in range(1,p+1):
        z=z*d%p
        if z==1:
            return i
    raise ValueError('No order found')


def self_test() -> int:
    rng=random.Random(20261028)
    count=0
    for p in [7,11,17,31,43,97,101,127,257,509]:
        for d in [2,3,5,7,11]:
            if math.gcd(d,p)!=1: continue
            order=multiplicative_order(d,p)
            for _ in range(24):
                x=rng.randrange(order)
                h=pow(d,x,p)
                summary=indexed_summary(d,h,p,0,order)
                assert summary[0]==0
                assert extract_index(summary,h,p)==x,(p,d,x,summary)
                multiplicity, lead=weighted_root_multiplicity(d,h,p,0,order)
                assert multiplicity==x+1 and lead!=0
                split=rng.randrange(order+1)
                a=indexed_summary(d,h,p,0,split)
                b=indexed_summary(d,h,p,split,order)
                assert merge(a,b,p)==summary
                j,k=rng.randrange(order),rng.randrange(order)
                exponent_multiply(d,h,p,j,k)
                count+=1
    return count


def main() -> None:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--p',type=int,default=101)
    parser.add_argument('--d',type=int,default=2)
    group=parser.add_mutually_exclusive_group()
    group.add_argument('--h',type=int)
    group.add_argument('--x',type=int)
    parser.add_argument('--lo',type=int,default=0)
    parser.add_argument('--hi',type=int)
    parser.add_argument('--skip-tests',action='store_true')
    args=parser.parse_args()
    if not args.skip_tests:
        print('Randomized tests passed:',self_test())
    h=args.h if args.h is not None else pow(args.d, args.x if args.x is not None else 37, args.p)
    hi=args.hi if args.hi is not None else args.p-1
    result=indexed_summary(args.d,h,args.p,args.lo,hi)
    recovered=extract_index(result,h,args.p)
    print(f'input: d={args.d}, h={h}, p={args.p}, interval=[{args.lo},{hi})')
    print(f'(failure product, derivative_z, derivative_t) = {result}')
    print(f'extracted exponent mod p: {recovered}')
    if recovered is not None:
        print(f'verification d^x mod p = {pow(args.d,recovered,args.p)}')
    print(f'arithmetic steps for full product: {hi-args.lo}')
    if hi-args.lo <= 100000:
        multiplicity, lead=weighted_root_multiplicity(args.d,h,args.p,args.lo,hi)
        print(f'weighted-product zero multiplicity: {multiplicity}, leading coefficient: {lead}')
    print('This is an index identity, not a speedup over generic DLP algorithms.')

if __name__=='__main__':
    main()
