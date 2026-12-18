# FIDAT | Programmer: Amirreza Nemati Mansour
"""Experimental tail targets. Base class retains original fit, Walker and plotting routines."""
import numpy as np
import pandas as pd
from calculations import Calculations as Base, QTableWidgetItem


# Extend the display by at least this percentage beyond the best feasible length.
# This setting never changes the search limits or the optimization table.
POST_OPTIMUM_PERCENT = 20


class SupplyExceeded(ValueError):
    """Rejected water balance. Only the plotting layer uses the diagnostic values."""
    def __init__(self, margin, ae, cu):
        super().__init__('Infiltration exceeds supplied volume; check inputs and hydraulic assumptions.')
        self.margin, self.ae, self.cu = margin, ae, cu


def balance(x, depth, requirement, width, vin):
    """Station depths in cm, x and width in m, volumes in m3. Linear segments."""
    x, d = np.asarray(x, float), np.asarray(depth, float)
    dx = np.diff(x)
    if (len(x)<2 or x[0]!=0 or d.shape!=x.shape or np.any(dx<=0) or
        not np.isfinite(np.r_[d,x,vin,width,requirement]).all() or
        np.any(d<0) or min(vin,width,requirement)<=0):
        raise ValueError('Check profile, spacing, net requirement and inflow volume.')
    # Depth has already been adjusted by P/W. Integrate all segments using W.
    scale = dx*width/100
    total = np.dot(scale, (d[:-1]+d[1:])/2)
    # Exact integral of max(depth-requirement,0), splitting at each crossing.
    lo = np.minimum(d[:-1],d[1:])-requirement
    hi = np.maximum(d[:-1],d[1:])-requirement
    excess = np.maximum(0,(hi+lo)/2)
    k = (lo<0)&(hi>0)
    excess[k] = hi[k]**2/(2*(hi[k]-lo[k]))
    dp = np.dot(scale,excess)
    useful = max(0,total-dp)
    # Only CU uses the downstream stations 1..L; volumes include station 0.
    z = d[1:]
    cu = max(0,100*(1-abs(z-z.mean()).sum()/z.sum())) if z.sum() else 0
    if total > vin + 1e-9*vin:
        raise SupplyExceeded(vin-total, useful/vin*100, cu)
    runoff = max(0,vin-total)
    return useful,dp,vin,runoff,cu,useful/vin*100,runoff/vin*100,dp/vin*100


def storage_efficiency(useful, length, width, requirement_cm):
    """Fraction of full root-zone demand stored, expressed as a percentage."""
    demand = length * width * requirement_cm / 100
    if not np.isfinite([demand,useful]).all() or demand <= 0 or not 0 <= useful <= demand*(1+1e-9):
        raise ValueError('Invalid beneficial storage or required volume.')
    return min(100., 100*useful/demand)


class Calculations(Base):
    search_min, search_max = 3, 999

    def perform_calculations(self):
        self.optimization_output = self.best = self.existing = self.profile = None
        self.over_supply = None
        try:
            with np.errstate(divide='raise', invalid='raise', over='raise'):
                super().perform_calculations()
        except (FloatingPointError, OverflowError, ZeroDivisionError, np.linalg.LinAlgError) as exc:
            raise ValueError('Unstable numerical fit. Check units, observations and selected model.') from exc

    def select_infiltration_equation(self,t,data,req,pw):
        pct = self.gui.tail_pct.value()
        self.target = req*pct/100
        if not np.isfinite([pct,self.target,pw]).all() or not 1<=pct<=200 or min(req,pw)<=0:
            raise ValueError('Positive requirement and P/W, and tail target between 1% and 200% required.')
        model,params,time,fit = super().select_infiltration_equation(t,data,self.target,pw)
        if not np.isreal(time) or not np.isfinite(time) or time<=0 or not np.isclose(
                self.compute_infiltration_in(time,model,params,pw),self.target):
            raise ValueError('Infiltration model cannot reach this tail target.')
        if not np.isfinite(params).all() or not np.isfinite(fit).all():
            raise ValueError('The fit returned non-finite values; check input units and model.')
        self.scenario = f'{model} | Tail target: {pct:g}% ({self.target:.2f} cm); requirement: {req:g} cm'
        return model,params,time,fit

    def calculate_infiltration_depth(self,model,params,pw,w,req,ai,x,ta,tr,time,q):
        cutoff = ta[-1]+time-tr[-1]
        opportunity = cutoff-ta+tr
        if cutoff<=0 or np.any(opportunity<=0):
            raise ValueError('Nonpositive opportunity time; check target and observations.')
        if model=='PHILIP' and params[0]+2*params[1]*np.sqrt(opportunity.max())<0:
            raise ValueError('Philip predicts decreasing infiltration in this profile. Check the fit.')
        self.profile_max_time = opportunity.max()
        return cutoff,opportunity,self.compute_infiltration_in(opportunity,model,params,pw)

    def calculate_volumes_and_indices(self,model,params,pw,w,req,ai,x,cutoff,time,d,q):
        self.existing = balance(x,d,req,w,cutoff*q)
        self.existing_wse = storage_efficiency(self.existing[0],x[-1],w,req)
        self.gui.editBox_Wse.setText(f'{self.existing_wse:.2f} %')
        self.profile = d
        return self.existing

    def optimize_furrow_length(self,model,params,pw,w,req,ai,q,time,p,r,pp,rr,RE):
        # Each candidate is evaluated at its own cutoff, including Full.
        if not np.isfinite(RE) or RE>22:
            raise ValueError(f'Fit error RE = {RE:.2f}% (maximum 22%). Check data or choose another equation.')
        if not np.isfinite([p,r,pp,rr,q,w]).all() or min(p,r,pp,rr,q,w)<=0:
            raise ValueError('Check advance/recession coefficients, inflow and width.')
        lower, upper = self.search_min, self.search_max
        if not 3 <= lower <= upper <= 5000:
            raise ValueError('Length range must satisfy 3 <= minimum <= maximum <= 5000 m.')
        x = np.arange(upper+1,dtype=float)
        # An unstable extrapolation far from the measurements must not cancel valid shorter designs.
        with np.errstate(over='ignore',invalid='ignore'):
            lag = (x/p)**(1/r)-(x/pp)**(1/rr)
        rows = []
        rejected = []
        for L in range(lower,upper+1):
            if not np.isfinite(lag[L]):
                break
            cutoff = lag[L]+time
            opportunity = cutoff-lag[:L+1]
            if cutoff<=0 or np.any(opportunity<=0):
                continue
            if model=='PHILIP' and params[0]+2*params[1]*np.sqrt(opportunity.max())<0:
                continue
            if not np.isclose(opportunity[-1],time,rtol=1e-8,atol=0):
                continue
            try:
                d = self.compute_infiltration_in(opportunity,model,params,pw)
                values = balance(x[:L+1],d,req,w,q*cutoff)
                wse = storage_efficiency(values[0],L,w,req)
            except SupplyExceeded as exc:
                rejected.append((L, exc.ae, exc.cu, exc.margin))
                continue
            except (ValueError, ArithmeticError):
                continue
            rows.append((L,*values,wse))
        if not rows:
            raise ValueError(f'No feasible length in {lower}–{upper} m. Check water supply, opportunity times and fit.')
        df = pd.DataFrame(rows,columns='X Vn Vdp Vin Vr CU AE TWR DPR WSE'.split())
        best = df.loc[df.AE.idxmax()].to_dict()
        best['X'] = int(best['X'])
        self.best = best
        self.over_supply = pd.DataFrame(rejected,columns=['X','AE','CU','margin']).set_index('X')
        self.gui.editBox_Wse2.setText(f"{best['WSE']:.2f} %")
        self.show_optimal_results(best,best['Vin']/q)
        self.plot_optimization_results(df,best,100)
        self.optimization_output = df.values
        table = self.gui.table1
        table.setRowCount(len(rows))
        for i,row in enumerate(rows):
            for j,v in enumerate(row):
                table.setItem(i,j,QTableWidgetItem(str(round(v,2))))
        self.gui.output_data_button.setEnabled(True)
        L = best['X']
        warnings = []
        if L in (lower,upper):
            warnings.append('search boundary')
        if L > self.max_observed_length:
            warnings.append('length extrapolated')
        if max(self.profile_max_time, time+lag[L]-lag[:L+1].min()) > self.max_observed_time:
            warnings.append('time extrapolated')
        if warnings:
            self.gui.length_optim_value.setText(f'Best feasible: {L} m | '+', '.join(warnings))
        note = f' | {len(rows)} feasible lengths (range {lower}–{upper} m)'
        next_L = best['X'] + 1
        if next_L in self.over_supply.index:
            gap = -self.over_supply.at[next_L,'margin']
            note += f' | {next_L} m: infiltration exceeds supply by {gap:.4f} m³'
        self.gui.statusBar().showMessage(self.scenario + note)

    def plot_optimization_results(self, df, optimal_result, AI):
        """Keep feasible designs separate from the unconstrained model preview."""
        L = int(optimal_result['X'])
        # Preserve the former visible range of feasible lengths (up to 2L).
        old_end = min(int(df.X.max()), 2*L)
        extension = int(np.ceil(L*POST_OPTIMUM_PERCENT/100))
        stop = min(self.search_max, max(old_end, L+extension))
        xs = np.arange(self.search_min, stop+1)
        valid = df.set_index('X').reindex(xs)
        preview = self.over_supply.reindex(xs)
        rejected = preview.margin.notna().to_numpy()
        boundary = '#39475b'
        warning = '#b44416'
        shade = '#ffecdf'
        blue = '#176fa6'
        # Gaps for invalid opportunity times remain blank, not interpolated.
        starts = np.flatnonzero(rejected & ~np.r_[False,rejected[:-1]])
        ends = np.flatnonzero(rejected & ~np.r_[rejected[1:],False])

        def highlight(ax):
            for start,end in zip(starts,ends):
                ax.axvspan(xs[start]-.5,xs[end]+.5,color=shade,zorder=0)

        def style(ax, ylabel):
            ax.axvline(L,color=boundary,linestyle='--',linewidth=1,zorder=1)
            ax.set(xlabel='Furrow length (m)',ylabel=ylabel)
            ax.tick_params(labelsize=9)
            ax.grid(axis='y',alpha=.22)
            ax.set_axisbelow(True)
            for edge in ('top','right'):
                ax.spines[edge].set_visible(False)

        for key in ('AE','CU'):
            fig = getattr(self.gui, f'figure_{key}_tab3')
            fig.clear()
            ax = fig.add_subplot(111)
            style(ax,key+' (%)')
            highlight(ax)
            ax.plot(xs,valid[key],color=blue,lw=1.8,marker='.' if len(df)<3 else None)
            if rejected.any():
                # Connect only adjacent samples. Never bridge an uncomputed length.
                series = preview[key].combine_first(valid[key]).to_numpy()
                for i,(start,end) in enumerate(zip(starts,ends)):
                    sl = slice(max(0,start-1),end+2)
                    ax.plot(xs[sl],series[sl],color=warning,ls='--',lw=1.8,
                            label='Model only (infeasible)' if i==0 else None)
                ax.legend(loc='lower left' if key=='CU' else 'upper left',fontsize=8)
            ax.scatter([L],[optimal_result[key]],color='#c41832',s=28,zorder=5)
            ax.set_xlim(max(0,self.search_min-3),stop+1)
            getattr(self.gui, f'canvas_{key}_tab3').draw()

        fig = self.gui.figure_TWR_tab3
        fig.clear()
        if rejected.any():
            ax, detail = fig.subplots(1,2,gridspec_kw={'width_ratios':[1.6,1]})
            # Signed residual, NOT negative runoff or a design recommendation.
            margin = preview.margin.combine_first(valid.Vr)
            start = max(self.search_min,L-max(5,extension//2))
            window = xs >= start
            style(detail,'Vin − infiltration (m³)')
            highlight(detail)
            detail.axhline(0,color=boundary,lw=.9)
            detail.plot(xs[window],margin[window],color=boundary,lw=1.4)
            detail.plot(xs[window],preview.margin[window],color=warning,lw=2,label='Infiltration > supply')
            detail.scatter([L],[margin.at[L]],color='#c41832',zorder=5,s=26)
            detail.set_xlim(start,stop+.5)
            detail.legend(loc='lower left',fontsize=8)
        else:
            ax = fig.add_subplot(111)
        style(ax,'Feasible designs (%)')
        for key,color in [('AE',blue),('TWR','#c86c00'),('DPR','#168457')]:
            ax.plot(xs,valid[key],label=key,color=color,lw=1.7,marker='.' if len(df)<3 else None)
        ax.legend(loc='best',fontsize=8)
        self.gui.canvas_TWR_tab3.draw()
