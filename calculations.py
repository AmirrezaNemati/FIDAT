# FIDAT | Programmer: Amirreza Nemati Mansour
import numpy as np
import pandas as pd
from PyQt5.QtWidgets import QMessageBox, QTableWidgetItem
from scipy.optimize import brentq
from inputs import number, field_parameters, observations
from scipy.optimize import curve_fit



class Calculations:
    def __init__(self, gui):
        self.gui = gui
        self.optimization_output = None

    def perform_calculations(self):
        total_data = self.get_table_data()

        # Read field inputs
        n_date, s_date, q_date1, W, I_Inff = field_parameters(self.gui)
        q_date = q_date1 * (100 / 6)

        # Calculate the wetted perimeter
        P_date = (0.265 * ((q_date * n_date) / np.sqrt(s_date)) ** 0.425) + 0.227
        self.gui.inputP_data.setText(f'{round(P_date,2)} (m)')
        P_W = P_date / W

        # Extract the observation arrays
        t_data, I_data, X_data, Ta_data, Tr_data = observations(total_data)
        self.max_observed_time, self.max_observed_length = t_data[-1], X_data[-1]

        # Select the infiltration equation
        infiltration_type, params, Tn_prime, Ie = self.select_infiltration_equation(
            t_data, I_data, I_Inff, P_W
        )

        # Compute error metrics
        self.calculate_error_metrics(I_data, Ie)

        # Evaluate the fit using RE

        RE = self.re
        self.evaluate_model(RE)


        # Calculate irrigation performance
        Tr_prime = Tr_data - Tr_data[0]
        AI = 100  # Original default AI

        Tco, Tn, I_In = self.calculate_infiltration_depth(
            infiltration_type, params, P_W, W, I_Inff, AI, X_data, Ta_data, Tr_prime, Tn_prime, q_date1
        )

        # Calculate volumes and performance indices
        Vn, Vdp, Vin, Vr, Cu, Ae, Twr, Dpr = self.calculate_volumes_and_indices(
            infiltration_type, params, P_W, W, I_Inff, AI, X_data, Tco, Tn, I_In, q_date1
        )

        # Display results in the interface
        self.display_results(Vn, Vdp, Vin, Vr, Cu, Ae, Twr, Dpr,Tco)

        # Plot the infiltration depth profile
        self.plot_infiltration_depth(X_data, I_In, I_Inff)

        # Fit the Walker curves
        p, r, p_prime, r_prime = self.walker_method(X_data, Ta_data, Tr_prime)
        if 'figure_advance' in vars(self.gui):
            self.plot_advance_recession(X_data, Ta_data, Tr_data, Tn_prime,
                                        p, r, p_prime, r_prime, Tco)

        # Optimize furrow length
        self.optimize_furrow_length(
            infiltration_type, params, P_W, W, I_Inff, AI, q_date1, Tn_prime, p, r, p_prime, r_prime, RE
        )

    def get_table_data(self):
        row_count = self.gui.table.rowCount()
        col_count = self.gui.table.columnCount()
        data = []
        for i in range(row_count):
            row = []
            for j in range(col_count):
                item = self.gui.table.item(i, j)
                val = number(item.text() if item else '', f'Row {i+1}, column {j+1}')
                row.append(val)
            data.append(row)
        return data

    def calculate_error_metrics(self, I_data, Ie):
        Im_Ie = np.abs(I_data - Ie)
        Im_Ie_power = Im_Ie ** 2
        Im_Ie_power_counter = len(Im_Ie_power)
        Im_Ie_sum = np.sum(Im_Ie)
        Im_Ie_power_sum = np.sum(Im_Ie_power)
        I_sum = np.sum(I_data)

        RE = (Im_Ie_sum / I_sum) * 100 if I_sum != 0 else 0
        RMSE = np.sqrt(Im_Ie_power_sum / Im_Ie_power_counter) if Im_Ie_power_counter != 0 else 0

        self.re = RE
        self.gui.editBox_Re.setText(f'{round(RE,2)} (%)')
        self.gui.editBox_Rmse.setText(str(round(RMSE,2)))

    def evaluate_model(self, RE):
        if RE < 10:
            self.gui.text_Atn.setText('Model is very good')
            self.gui.text_Atn.setStyleSheet("""
                    background-color: lightgreen;
                    color: green;
                    border: 2px solid green;
                    padding: 5px;
                    font-weight: bold;
                    font-size: 18px;
                    border-radius: 5px;                        
                """)
        elif 10 <= RE < 15:
            self.gui.text_Atn.setText('Model is good')
            self.gui.text_Atn.setStyleSheet("""
                    background-color: lightblue;
                    color: blue;
                    border: 2px solid blue;
                    padding: 5px;
                    font-weight: bold;
                    font-size: 18px;
                    border-radius: 5px;                        
                """)
        elif 15 <= RE < 20:
            self.gui.text_Atn.setText('Model is acceptable')
            self.gui.text_Atn.setStyleSheet("""
                    background-color: lightyellow;
                    color: orange;
                    border: 2px solid orange;
                    padding: 5px;
                    font-weight: bold;
                    font-size: 18px;
                    border-radius: 5px;                        
                """)
        else:
            self.gui.text_Atn.setText('Model is poor')
            self.gui.text_Atn.setStyleSheet("color: red; background-color: pink;")
            self.gui.text_Atn.setStyleSheet("""
                    background-color: pink;
                    color: red;
                    border: 2px solid red;
                    padding: 5px;
                    font-weight: bold;
                    font-size: 18px;
                    border-radius: 5px;                        
                """) 

    def select_infiltration_equation(self, t_data, I_data, I_Inff, P_W):
        """Fit the infiltration model selected by the user."""
        if self.gui.radio_scs.isChecked():
            infiltration_type = 'SCS'
            # SCS model
            a, b, c, Tn_prime, Ie = self.calc_scs_params(t_data, I_data, I_Inff, P_W)
            params = (a, b, c)
            self.gui.scs_a_edit.setText(str(round(a,2)))
            self.gui.scs_b_edit.setText(str(round(b,2)))
            self.gui.scs_c_edit.setText(str(round(c,2)))

        elif self.gui.radio_philip.isChecked():
            infiltration_type = 'PHILIP'
            S, A, Tn_prime, Ie = self.calc_philip_params(t_data, I_data, I_Inff, P_W)
            params = (S, A)
            self.gui.philip_s_edit.setText(str(round(S,2)))
            self.gui.philip_A_edit.setText(str(round(A,2)))

        elif self.gui.radio_kostiakov.isChecked():
            infiltration_type = 'KOSTIAKOV'
            C, a, Tn_prime, Ie = self.calc_kostiakov_params(t_data, I_data, I_Inff, P_W)
            params = (C, a)
            self.gui.kos_c_edit.setText(str(round(C,2)))
            self.gui.kos_a_edit.setText(str(round(a,2)))

        elif self.gui.radio_kostiakovlewis.isChecked():
            infiltration_type = 'KOSTIAKOVLEWIS'
            a, b, f0, Tn_prime, Ie = self.calc_kostiakovlewis_params(t_data, I_data, I_Inff, P_W)
            params = (a, b, f0)
            self.gui.koslew_c_edit.setText(str(round(a,2)))
            self.gui.koslew_a_edit.setText(str(round(b,2)))
            self.gui.koslew_f_edit.setText(str(round(f0,2)))

        else:
            QMessageBox.warning(self.gui, 'Error', 'Please select an infiltration equation.')
            raise ValueError("No infiltration equation selected.")

        return infiltration_type, params, Tn_prime, Ie

    def calc_scs_params(self, t_data, I_data, I_Inff, P_W):
        mask = (t_data > 0) & (I_data > 0.7)
        if mask.sum() < 2:
            raise ValueError('SCS needs at least two positive times with infiltration > 0.7 cm.')
        t_data1 = t_data[mask]
        I_C = I_data[mask] - 0.7

        log_I_C = np.log10(I_C)
        log_t_data = np.log10(t_data1)
        slope, intercept = np.polyfit(log_t_data, log_I_C, 1)

        b = slope
        a = 10 ** intercept
        c = 0.7

        if b <= 0 or np.ptp(I_C) == 0 or a <= 0 or I_Inff <= c*P_W:
            raise ValueError(f'SCS requires an increasing fit and a tail target above {c*P_W:.5g} cm.')
        Tn_prime = ((I_Inff / P_W - c) / a) ** (1 / b)
        Ie = (a * t_data ** b) + c
        return a, b, c, Tn_prime, Ie

    def calc_philip_params(self, t_data, I_data, I_Inff, P_W):
        if len(t_data)<3:
            raise ValueError('Philip requires at least three observations.')
        t_step = np.diff(t_data)
        I_step = np.diff(I_data)
        i = I_step / t_step
        sqrt_tData = 1 / np.sqrt(t_data[1:])
        slope, intercept = np.polyfit(sqrt_tData, i, 1)

        S = 2 * slope
        A = intercept

        # Solve for sqrt(t) on the increasing branch, without subtractive cancellation.
        y = I_Inff / P_W
        disc = S*S + 4*A*y
        if S < -1e-12 or disc < 0 or S + 2*A*np.sqrt(t_data[-1]) < 0:
            raise ValueError('Philip fit decreases over the observed interval or cannot reach the target.')
        S = max(0.,S)
        root = S + np.sqrt(S*S + 4*A*y)
        if root <= 0:
            raise ValueError('Philip fit cannot reach the requested depth.')
        Tn_prime = (2*y / root)**2
        Ie = S * np.sqrt(t_data) + A * t_data
        return S, A, Tn_prime, Ie

    def calc_kostiakov_params(self, t_data, I_data, I_Inff, P_W):
        mask = (t_data > 0) & (I_data > 0)
        if mask.sum() < 2 or np.ptp(I_data[mask]) == 0:
            raise ValueError('Kostiakov needs two distinct positive depths at positive times.')
        log_t = np.log10(t_data[mask])
        log_I = np.log10(I_data[mask])

        slope, intercept = np.polyfit(log_t, log_I, 1)
        a = slope
        C = 10 ** intercept

        if a<=0 or C<=0:
            raise ValueError('Kostiakov requires positive fitted coefficients.')
        Tn_prime = ((I_Inff / P_W) / C) ** (1 / a)
        Ie = C * t_data ** a
        return C, a, Tn_prime, Ie

    def calc_kostiakovlewis_params(self, t_data, I_data, I_Inff, P_W):
        # I_step = np.diff(I_data)
        # t_step = np.diff(t_data)
        # i = I_step / t_step

        # f0 = np.min(i)
        # i_f0 = i - f0
        # valid_indices = i_f0 > 0
        # i_f0 = i_f0[valid_indices]
        # t_data1 = t_data[1:][valid_indices]

        # log_t = np.log10(t_data1)
        # log_i_f0 = np.log10(i_f0)
        # slope, intercept = np.polyfit(log_t, log_i_f0, 1)
        # b = slope + 1
        # a = (10 ** intercept) / b

        # def func(t):
        #     return (a * t ** b + f0 * t) * P_W - I_Inff

        # Tn_prime = fsolve(func, x0=1)[0]
        # t_data_safe = np.where(t_data <= 0, 1e-6, t_data)
        # Ie = a * t_data_safe ** b + f0 * t_data_safe
        # return a, b, f0, Tn_prime, Ie


       
        # Convert inputs to NumPy arrays
        t_data = np.array(t_data, dtype=float)
        I_data = np.array(I_data, dtype=float)

        # Copy the data before replacing zeros
        t_data_safe = np.copy(t_data)
        I_data_safe = np.copy(I_data)

        # Replace nonpositive times with a small positive value
        t_data_safe[t_data_safe <= 0] = 1e-6

        # Define the Kostiakov-Lewis infiltration function
        def kostiakov_lewis(t, a, b, f0):
            return a * t**b + f0 * t

        # Fit a, b and f0
        if (t_data>0).sum()<3:
            raise ValueError('Kostiakov-Lewis needs at least three positive observation times.')
        popt, _ = curve_fit(kostiakov_lewis, t_data_safe, I_data_safe, bounds=(0, np.inf), max_nfev=4000)
        a, b, f0 = popt

        # Define the equation for the required opportunity time
        def func(t):
            return (a * t**b + f0 * t) * P_W - I_Inff

        # Bracket a positive root rather than iterating through negative times.
        high = float(t_data[-1])
        for _ in range(100):
            if func(high) >= 0:
                break
            high *= 2
        else:
            raise ValueError('Kostiakov-Lewis could not bracket a time for this tail target.')
        Tn_prime = brentq(func, 0., high, xtol=1e-14, maxiter=250)

        # Compute cumulative infiltration from the fitted parameters
        Ie = kostiakov_lewis(t_data_safe, a, b, f0)

        return a, b, f0, Tn_prime, Ie

    def calculate_infiltration_depth(self, infiltration_type, params, P_W, W, I_Inff, AI, X_data, Ta_data, Tr_prime, Tn_prime, q_date1):
        # Find the AI station index
        index_AII = np.max(X_data) * (AI / 100)
        desired_index = np.ceil(index_AII)
        index_AI = (X_data == desired_index)

        if not np.any(index_AI):
            QMessageBox.critical(self.gui, 'Error', 'Index for AI not found. Check input data.')
            raise ValueError("Index for AI not found.")

        Ta_index = Ta_data[index_AI][0]
        Tr_prime_index = Tr_prime[index_AI][0]

        Tco = Ta_index + Tn_prime - Tr_prime_index
        Tn = Tco - Ta_data + Tr_prime
        Tn[Tn < 0] = 0

        # Calculate infiltration depth (I_In)
        I_In = self.compute_infiltration_in(Tn, infiltration_type, params, P_W)
        return Tco, Tn, I_In

    def compute_infiltration_in(self, Tn, infiltration_type, params, P_W):
        if infiltration_type == 'SCS':
            a, b, c = params
            return ((a * Tn ** b) + c) * P_W
        elif infiltration_type == 'PHILIP':
            S, A = params
            return (S * np.sqrt(Tn) + A * Tn) * P_W
        elif infiltration_type == 'KOSTIAKOV':
            C, a = params
            return (C * Tn ** a) * P_W
        elif infiltration_type == 'KOSTIAKOVLEWIS':
            a, b, f0 = params
            return (a * Tn ** b + f0 * Tn) * P_W
        else:
            raise ValueError("Invalid infiltration type.")

    def calculate_volumes_and_indices(self, infiltration_type, params, P_W, W, I_Inff, AI, X_data, Tco, Tn, I_In, q_date1):
        # Calculate parameters
        I_prev = I_In[:-1]
        I_curr = I_In[1:]
        ΔX = np.diff(X_data)
        # Calculate Vi
        Vi = ((I_prev + I_curr) / 2) * ΔX * W / 100
        I_In1 = I_curr

        V_I = np.sum(Vi)
        Amir = I_In1 <= I_Inff
        Vi_sum = Vi[Amir]

        if AI == 100:
            Vn = X_data[-1] * (I_Inff / 100) * W
        else:
            Vn = (X_data[-1] * AI / 100) * (I_Inff / 100) * W + np.sum(Vi_sum)
        Vn = max(Vn, 0)

        Vdp = max(V_I - Vn, 0)
        Vin = max(Tco * q_date1, 0)
        Vr = max(Vin - V_I, 0)

        # Calculate CU
        aveRage_I = np.mean(I_In1)
        Cu = (1 - np.sum(np.abs(I_In1 - aveRage_I)) / np.sum(I_In1)) * 100 if np.sum(I_In1) != 0 else 0
        Cu = max(Cu, 0)

        # Compute AE, TWR and DPR
        Ae = (Vn / Vin) * 100 if Vin != 0 else 0
        Twr = (Vr / Vin) * 100 if Vin != 0 else 0
        Dpr = (Vdp / Vin) * 100 if Vin != 0 else 0

        return Vn, Vdp, Vin, Vr, Cu, Ae, Twr, Dpr

    def display_results(self, Vn, Vdp, Vin, Vr, Cu, Ae, Twr, Dpr,Tco):
        self.gui.editBox_Vn.setText(f'{max(0, round(Vn, 2))} (m3)')
        self.gui.editBox_Vdp.setText(f'{max(0, round(Vdp, 2))} (m3)')
        self.gui.editBox_Vin.setText(f'{max(0, round(Vin, 2))} (m3)')
        self.gui.editBox_Vr.setText(f'{max(0, round(Vr, 2))} (m3)')
        self.gui.editBox_Cu.setText(f'{max(0, round(Cu, 2))} (%)')
        self.gui.editBox_Ae.setText(f'{max(0, round(Ae, 2))} (%)')
        self.gui.editBox_Twr.setText(f'{max(0, round(Twr, 2))} (%)')
        self.gui.editBox_Dpr.setText(f'{max(0, round(Dpr, 2))} (%)')
        self.gui.editBox_tco.setText(f'{max(0, round(Tco, 2))} (min)')

    def plot_infiltration_depth(self, X_data, I_In, I_Inff):
        self.gui.figure_tab2.clear()
        ax = self.gui.figure_tab2.add_subplot(111)
        x, z = np.asarray(X_data, float), np.asarray(I_In, float)
        req = float(I_Inff)
        z = np.where(np.isclose(z, req, atol=1e-8, rtol=0), req, z)
        ax.set_axisbelow(True)
        ax.grid(True, color='#d6dfe8', linewidth=.6)
        ax.fill_between(x, 0, z, color='#d9efff', label='Useful water')
        if np.any(z > req):
            ax.fill_between(x, z, req, where=z >= req, interpolate=True,
                            color='#75baf4', label='Excess')
        if np.any(z < req):
            ax.fill_between(x, z, req, where=z <= req, interpolate=True,
                            color='#ffd397', label='Deficit')
        ax.plot(x, z, color='#075cb7', lw=1.9, label='Infiltration')
        ax.axhline(req, color='#c42d36', ls='--', lw=1.5, label=f'Need: {req:g} cm')
        ax.set_xlim(x[0], x[-1])
        ax.set_ylim(1.10 * max(req, z.max()), 0)
        ax.set_xlabel('Distance along furrow (m)')
        ax.set_ylabel('Depth (cm)')
        ax.set_title(f'Infiltration along furrow  |  Tail: {z[-1]:.2f} cm', fontsize=11, pad=25)
        ax.legend(loc='lower left', bbox_to_anchor=(0, 1.005, 1, .1),
                  ncol=5, mode='expand', frameon=False, fontsize=8, borderaxespad=0)
        self.gui.canvas_tab2.draw()

    def plot_advance_recession(self, x, ta, tr, required, p, r, pp, rr, cutoff):
        # The five-column format uses inlet recession as the field cutoff reference.
        fig = self.gui.figure_advance
        fig.clear()
        ax = fig.add_subplot(111)
        ax.set_axisbelow(True)
        ax.grid(color='#d6dfe8', lw=.6)
        u = np.linspace(0, x[-1], 501)
        for name, values, scale, power, offset, color, marker in (
                ('advance', ta, p, r, 0, '#075cb7', 'o'),
                ('recession', tr, pp, rr, tr[0], '#b54b16', 's')):
            ax.scatter(x, values, color=color, marker=marker, s=29, edgecolors='white',
                       linewidths=.6, zorder=4, clip_on=False, label='Measured '+name)
            if power > 0 and scale > 0:
                with np.errstate(over='ignore', invalid='ignore'):
                    fit = offset + (u / scale) ** (1 / power)
                ax.plot(u, fit, color=color, lw=1.8, label='Fitted '+name)
        ax.axhline(tr[0], color='#505b6a', ls='--', lw=1.4,
                   label=f'Field cutoff (assumed): {tr[0]:g} min')
        ax.axhline(cutoff, color='#bf2538', ls=(0, (6, 2, 1, 2)), lw=1.5,
                   label=f'Calculated cutoff: {cutoff:.2f} min')
        # Draw the required interval, not the observed interval tr[-1] - ta[-1].
        start = ta[-1]
        end = start + required
        green = '#00765b'
        ax.annotate('', xy=(x[-1], end), xytext=(x[-1], start),
                    arrowprops=dict(arrowstyle='<->', color=green, lw=1.8,
                                    shrinkA=0, shrinkB=0), zorder=5)
        ax.plot([x[-1]]*2, [start, end], marker='_', ms=11, ls='none',
                color=green, clip_on=False, zorder=5)
        ax.spines['right'].set_visible(False)
        ax.set_xlim(0, x[-1])
        ax.set_ylim(0, 1.08 * max(end, ax.dataLim.ymax))
        ax.set_xlabel('Distance along furrow (m)')
        ax.set_ylabel('Time (min)')
        ax.set_title('Advance and Recession Curves', fontsize=11, pad=36)
        ax.text(1.025, (start + end) / 2,
                'Required tail\nopportunity time\n' + rf"$T_n^\prime$ = {required:.2f} min",
                transform=ax.get_yaxis_transform(), ha='left', va='center',
                fontsize=8.5, color=green)
        ax.legend(loc='lower left', bbox_to_anchor=(0, 1.0, 1, .1),
                  bbox_transform=ax.transAxes, borderaxespad=.25, ncol=3,
                  mode='expand', frameon=False, fontsize=8, handlelength=2.4)
        self.gui.canvas_advance.draw()
        profile = self.gui.figure_tab2.axes[0]
        profile.set_title(f'Infiltration Depth Profile at Calculated Cutoff ({cutoff:.2f} min)',
                          fontsize=10, pad=25)
        self.gui.canvas_tab2.draw()

    def walker_method(self, X_data, Ta_data, Tr_prime):
        # Walker method
        valid_indices = (Ta_data > 0) & (X_data > 0)
        p_Walker = np.log10(Ta_data[valid_indices])
        R_Walker = np.log10(X_data[valid_indices])

        if len(p_Walker) < 2 or len(R_Walker) < 2:
            QMessageBox.critical(self.gui, 'Error', 'Insufficient valid data points for Walker method.')
            raise ValueError("Insufficient data for Walker method.")

        slope, intercept = np.polyfit(p_Walker, R_Walker, 1)
        r = slope
        p = 10 ** intercept

        valid_indices_prime = (Tr_prime > 0) & (X_data > 0)
        p_prime_Walker = np.log10(Tr_prime[valid_indices_prime])
        R_prime_Walker = np.log10(X_data[valid_indices_prime])

        if len(p_prime_Walker) < 2 or len(R_prime_Walker) < 2:
            QMessageBox.critical(self.gui, 'Error', 'Insufficient valid data points for Walker method (recession).')
            raise ValueError("Insufficient data for Walker method (recession).")

        slope_prime, intercept_prime = np.polyfit(p_prime_Walker, R_prime_Walker, 1)
        r_prime = slope_prime
        p_prime = 10 ** intercept_prime

        self.gui.editBox_P_walker.setText(str(round(p,2)))
        self.gui.editBox_R_walker.setText(str(round(r,2)))
        self.gui.editBox_p_walker.setText(str(round(p_prime,2)))
        self.gui.editBox_r_walker.setText(str(round(r_prime,2)))

        return p, r, p_prime, r_prime

    def optimize_furrow_length(self, infiltration_type, params, P_W, W, I_Inff, AI, q_date1, Tn_prime, p, r, p_prime, r_prime, RE):
        # Find the optimal cutoff using calculate_Ae
        optimal_Tco = self.calculate_Ae(p, r, p_prime, r_prime, Tn_prime, AI, I_Inff, W, q_date1)

        # Lists for storing results
        list_Vn = []
        list_Vdp = []
        list_Vin = []
        list_Vr = []
        list_Cu = []
        list_Ae = []
        list_Twr = []
        list_Dpr = []
        list_furrow_length = []
        list_I_In1_2 = []

        # Evaluate alternative furrow lengths
        for furrow_length in range(1, 1000, 1):
            list_furrow_length.append(furrow_length)

            T_pishravi = (furrow_length / p) ** (1 / r)
            T_pasravi = (furrow_length / p_prime) ** (1 / r_prime)

            Tco1 = T_pishravi + Tn_prime - T_pasravi
            Tn1 = optimal_Tco - T_pishravi + T_pasravi
            Tn1 = np.maximum(Tn1, 0)

            # Infiltration at the new length
            I_Tn11 = self.compute_infiltration_in(Tn1, infiltration_type, params, P_W)
            I_In1_2 = np.round(I_Tn11, 4)
            list_I_In1_2.append(I_In1_2)

            if len(list_I_In1_2) <= 2:
                # At least three infiltration values are required.
                continue

            # Compute Vi for this scenario
            Vi_list = []
            for i in range(1, len(list_I_In1_2)):
                vi = ((list_I_In1_2[i - 1] + list_I_In1_2[i]) / 200) * 1 * P_W
                Vi_list.append(vi)

            # Calculate Vn from AI
            if AI == 100:
                Vn1 = furrow_length * (I_Inff / 100) * W
            else:
                Vn1 = (furrow_length * AI / 100) * (I_Inff / 100) * W

            Vdp1 = np.sum(Vi_list) - Vn1
            Vin1 = Tco1 * q_date1
            Vr1 = Vin1 - np.sum(Vi_list)

            # Calculate CU
            aveRage_I1 = np.mean(list_I_In1_2)
            cumulative_I = np.sum(list_I_In1_2)
            I_diff = np.abs(list_I_In1_2 - aveRage_I1)
            Cu1 = (1 - (np.sum(I_diff) / cumulative_I)) * 100 if cumulative_I != 0 else 0

            Ae1 = (Vn1 / Vin1) * 100 if Vin1 != 0 else 0
            Twr1 = (Vr1 / Vin1) * 100 if Vin1 != 0 else 0
            Dpr1 = (Vdp1 / Vin1) * 100 if Vin1 != 0 else 0

            list_Vn.append(Vn1)
            list_Vdp.append(Vdp1)
            list_Vin.append(Vin1)
            list_Vr.append(Vr1)
            list_Cu.append(Cu1)
            list_Ae.append(Ae1)
            list_Twr.append(Twr1)
            list_Dpr.append(Dpr1)

        # Find the optimal length
        max_index = np.argmax(list_Ae)

        # Ensure equal array lengths
        min_length = min(
            len(list_furrow_length),
            len(list_Vn),
            len(list_Vdp),
            len(list_Vin),
            len(list_Vr),
            len(list_Cu),
            len(list_Ae),
            len(list_Twr),
            len(list_Dpr)
        )

        # Trim the data to min_length
        list_furrow_length = list_furrow_length[:min_length]
        list_Vn = list_Vn[:min_length]
        list_Vdp = list_Vdp[:min_length]
        list_Vin = list_Vin[:min_length]
        list_Vr = list_Vr[:min_length]
        list_Cu = list_Cu[:min_length]
        list_Ae = list_Ae[:min_length]
        list_Twr = list_Twr[:min_length]
        list_Dpr = list_Dpr[:min_length]

        try:
            optimal_result = {
                'X': list_furrow_length[max_index + 2], # baryeh inkeh do to item azf shodeh az list
                'Vn': list_Vn[max_index],
                'Vdp': list_Vdp[max_index],
                'Vin': list_Vin[max_index],
                'Vr': list_Vr[max_index],
                'CU': list_Cu[max_index],
                'AE': list_Ae[max_index],
                'TWR': list_Twr[max_index],
                'DPR': list_Dpr[max_index]
            }
        except:
                optimal_result = {
                'X': list_furrow_length[max_index],
                'Vn': list_Vn[max_index],
                'Vdp': list_Vdp[max_index],
                'Vin': list_Vin[max_index],
                'Vr': list_Vr[max_index],
                'CU': list_Cu[max_index],
                'AE': list_Ae[max_index],
                'TWR': list_Twr[max_index],
                'DPR': list_Dpr[max_index]
            }

        df = pd.DataFrame({
            'X': list_furrow_length,
            'Vn': list_Vn,
            'Vdp': list_Vdp,
            'Vin': list_Vin,
            'Vr': list_Vr,
            'CU': list_Cu,
            'AE': list_Ae,
            'TWR': list_Twr,
            'DPR': list_Dpr
        })

        self.show_optimal_results(optimal_result,optimal_Tco)
        self.plot_optimization_results(df, optimal_result, AI)

        # Check model error
        if optimal_result['X'] >= 1000 or RE > 22:
            QMessageBox.critical(self.gui, 'Error', 'Model is poor, please change your equation.')
            self.gui.output_data_button.setEnabled(False)
            self.gui.table1.setRowCount(0)
        else:
            max_X = optimal_result['X'] * (1 / (AI / 100)) + 0.25 * optimal_result['X']
            self.optimization_output = df[df['X'] <= max_X].values
            self.gui.table1.setRowCount(len(self.optimization_output))
            for i, row in enumerate(self.optimization_output):
                for j, value in enumerate(row):
                    item = QTableWidgetItem(str(round(value,2)))
                    self.gui.table1.setItem(i, j, item)
            self.gui.output_data_button.setEnabled(True)

    def show_optimal_results(self, optimal_result,optimal_Tco):
        self.gui.editBox_Vn2.setText(f'{max(0, round(optimal_result["Vn"], 2))} (m3)')
        self.gui.editBox_Vdp2.setText(f'{max(0, round(optimal_result["Vdp"], 2))} (m3)')
        self.gui.editBox_Vin2.setText(f'{max(0, round(optimal_result["Vin"], 2))} (m3)')
        self.gui.editBox_Vr2.setText(f'{max(0, round(optimal_result["Vr"], 2))} (m3)')
        self.gui.editBox_Cu2.setText(f'{max(0, round(optimal_result["CU"], 2))} (%)')
        self.gui.editBox_Ae2.setText(f'{max(0, round(optimal_result["AE"], 2))} (%)')
        self.gui.editBox_Twr2.setText(f'{max(0, round(optimal_result["TWR"], 2))} (%)')
        self.gui.editBox_Dpr2.setText(f'{max(0, round(optimal_result["DPR"], 2))} (%)')
        self.gui.editBox_Tco.setText(f'{max(0, round(optimal_Tco))} (min)')

        self.gui.length_optim_value.setText(f'Optimal Furrow length: {str(optimal_result["X"])} (m)')
        self.gui.length_optim_value.setStyleSheet("""
            background-color: yellow;  /* Yellow highlight */
            color: black;              /* Black text for contrast */
            border: 2px solid orange;  /* Orange border */
            padding: 5px;              /* Inner spacing */
            border-radius: 5px;        /* Rounded corners */
            font-size: 13px;  /* Font size */

        """)

    def plot_optimization_results(self, df, optimal_result, AI):
        # Limit the plotted data range
        optimal_length = optimal_result['X']
        max_length = 2 * optimal_length  # Adjust as needed
        valid_indices = df['X'] <= max_length
        filtered_df = df[valid_indices]

        # AE plot
        self.gui.figure_AE_tab3.clear()
        ax = self.gui.figure_AE_tab3.add_subplot(111)
        ax.plot(filtered_df['X'], filtered_df['AE'])
        ax.axvline(optimal_length, color='#444444', linestyle='--', linewidth=1, zorder=1)
        ax.plot(optimal_result['X'], optimal_result['AE'], 'ro')  # Optimal point
        ax.set_xlabel('X(m)')
        ax.set_ylabel('AE(%)')

        widget_width = self.gui.canvas_AE_tab3.width()  # Widget width in pixels
        dpi = self.gui.figure_AE_tab3.dpi  # Dots per inch
        width_in_inches = widget_width / dpi
        height_in_inches = 2  # Fixed height
        self.gui.figure_AE_tab3.set_size_inches(width_in_inches, height_in_inches)  # Resize the AE plot
        
        self.gui.canvas_AE_tab3.draw()



        # CU plot
        self.gui.figure_CU_tab3.clear()
        ax = self.gui.figure_CU_tab3.add_subplot(111)
        ax.plot(filtered_df['X'], filtered_df['CU'])
        ax.axvline(optimal_length, color='#444444', linestyle='--', linewidth=1, zorder=1)
        ax.set_xlabel('X(m)')
        ax.set_ylabel('CU(%)')
        
        widget_width = self.gui.canvas_CU_tab3.width()  # Widget width in pixels
        dpi = self.gui.figure_CU_tab3.dpi  # Dots per inch
        width_in_inches = widget_width / dpi
        height_in_inches = 2  # Fixed height
        self.gui.figure_CU_tab3.set_size_inches(width_in_inches, height_in_inches)  # Resize the CU plot

        self.gui.canvas_CU_tab3.draw()




        # AE, TWR and DPR plot
        self.gui.figure_TWR_tab3.clear()
        ax = self.gui.figure_TWR_tab3.add_subplot(111)
        ax.plot(filtered_df['X'], filtered_df['AE'], label='AE')
        ax.plot(filtered_df['X'], filtered_df['TWR'], label='TWR')
        ax.plot(filtered_df['X'], filtered_df['DPR'], label='DPR')
        ax.axvline(optimal_length, color='#444444', linestyle='--', linewidth=1, zorder=1)
        ax.legend()
        ax.set_xlabel('X(m)')
        ax.set_ylabel('AE-TWR-DPR(%)')
        
        widget_width = self.gui.canvas_TWR_tab3.width()  # Widget width in pixels
        dpi = self.gui.figure_TWR_tab3.dpi  # Dots per inch
        width_in_inches = widget_width / dpi
        height_in_inches = 2  # Fixed height
        self.gui.figure_TWR_tab3.set_size_inches(width_in_inches, height_in_inches)  # Resize the combined plot

        self.gui.canvas_TWR_tab3.draw()

    def calculate_Ae(self, p, r, p_prime, r_prime, Tn_prime, AI, I_Inff, W, q_date1):
        """Find the cutoff time that maximizes AE."""
        list_Ae = []
        list_Tco = []

        for furrow_length in range(1, 1000, 1):
            T_pishravi = (furrow_length / p) ** (1 / r)
            T_pasravi = (furrow_length / p_prime) ** (1 / r_prime)
            Tco1 = T_pishravi + Tn_prime - T_pasravi
            list_Tco.append(Tco1)

            if AI == 100:
                Vn1 = furrow_length * (I_Inff / 100) * W
            else:
                Vn1 = (furrow_length * AI / 100) * (I_Inff / 100) * W

            Vin1 = Tco1 * q_date1
            Ae1 = (Vn1 / Vin1) * 100 if Vin1 != 0 else 0
            list_Ae.append(Ae1)

        max_index = np.argmax(list_Ae)
        return list_Tco[max_index]

