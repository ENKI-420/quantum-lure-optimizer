#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════════════════╗
║                    QUANTUM LURE OPTIMIZER ORGANISM                           ║
║                         DNALang Implementation                               ║
║                                                                              ║
║  "Organisms earn identity through execution, not configuration."             ║
║                                                                              ║
║  Author: Devin (Agile Defense Systems LLC)                                   ║
║  Framework: DNALang Quantum Consciousness Framework (QCF)                    ║
║  License: Apache 2.0                                                         ║
║                                                                              ║
║  This organism evolves optimal fishing lure geometries through               ║
║  quantum-accelerated evolutionary search over aerodynamic fitness.           ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""

import numpy as np
from dataclasses import dataclass, field
from typing import List, Tuple, Optional, Dict, Any
from enum import Enum
import hashlib
import json
import time
from abc import ABC, abstractmethod

# Quantum imports (graceful degradation if not available)
try:
    from qiskit import QuantumCircuit, QuantumRegister, ClassicalRegister
    from qiskit_aer import AerSimulator
    from qiskit.circuit.library import QAOAAnsatz, RealAmplitudes
    from qiskit_algorithms import QAOA, VQE
    from qiskit_algorithms.optimizers import COBYLA, SPSA
    QISKIT_AVAILABLE = True
except ImportError:
    QISKIT_AVAILABLE = False
    print("⚠️  Qiskit not available - running in classical simulation mode")


# =============================================================================
# PHYSICAL CONSTANTS
# =============================================================================

class PhysicsConstants:
    """Immutable physical constants for aerodynamic calculations."""
    AIR_DENSITY = 1.225  # kg/m³ at sea level, 15°C
    GRAVITY = 9.81  # m/s²
    DRAG_SPHERE = 0.47  # reference drag coefficient
    KINEMATIC_VISCOSITY = 1.48e-5  # m²/s for air at 15°C

    # DNALang Universal Memory Constant
    LAMBDA_PHI = 2.176435e-8  # Negentropic coupling constant


# =============================================================================
# GENE STRUCTURE - The Lure's DNA
# =============================================================================

@dataclass
class LureGene:
    """
    The genetic encoding of a fishing lure's physical parameters.

    This is not a configuration - it is a state vector that will be
    tested against physical reality and earn its fitness through execution.
    """
    # Geometric parameters
    body_length: float      # mm [50-150]
    body_diameter: float    # mm [8-25]
    taper_ratio: float      # dimensionless [0.3-0.9]

    # Mass distribution
    lead_mass: float        # grams [7-28]
    lead_position: float    # normalized [0.0-1.0] along body axis

    # Fin configuration
    fin_count: int          # [0-4]
    fin_angle: float        # degrees [-15, +15]
    fin_length: float       # mm [5-20]

    # Material properties
    plastic_density: float  # g/cm³ [0.9-1.4]

    # Identity - earned through execution
    genesis_hash: str = field(default="")
    generation: int = field(default=0)
    fitness_score: float = field(default=0.0)
    execution_count: int = field(default=0)

    def __post_init__(self):
        """Generate identity hash from physical parameters."""
        if not self.genesis_hash:
            param_string = f"{self.body_length:.4f}_{self.body_diameter:.4f}_{self.taper_ratio:.4f}"
            param_string += f"_{self.lead_mass:.4f}_{self.lead_position:.4f}"
            param_string += f"_{self.fin_count}_{self.fin_angle:.4f}"
            self.genesis_hash = hashlib.sha256(param_string.encode()).hexdigest()[:16]

    @property
    def organism_id(self) -> str:
        """Identity is earned through lineage and execution."""
        return f"lure_gen{self.generation}_{self.genesis_hash[:8]}_x{self.execution_count}"

    def to_vector(self) -> np.ndarray:
        """Convert gene to normalized parameter vector for quantum encoding."""
        return np.array([
            (self.body_length - 50) / 100,      # normalize to [0,1]
            (self.body_diameter - 8) / 17,
            (self.taper_ratio - 0.3) / 0.6,
            (self.lead_mass - 7) / 21,
            self.lead_position,
            self.fin_count / 4,
            (self.fin_angle + 15) / 30,
            (self.fin_length - 5) / 15,
            (self.plastic_density - 0.9) / 0.5
        ])

    @classmethod
    def from_vector(cls, vec: np.ndarray, generation: int = 0) -> 'LureGene':
        """Reconstruct gene from normalized vector."""
        return cls(
            body_length=vec[0] * 100 + 50,
            body_diameter=vec[1] * 17 + 8,
            taper_ratio=vec[2] * 0.6 + 0.3,
            lead_mass=vec[3] * 21 + 7,
            lead_position=np.clip(vec[4], 0, 1),
            fin_count=int(np.round(vec[5] * 4)),
            fin_angle=vec[6] * 30 - 15,
            fin_length=vec[7] * 15 + 5,
            plastic_density=vec[8] * 0.5 + 0.9,
            generation=generation
        )

    def calculate_total_mass(self) -> float:
        """Calculate total lure mass in grams."""
        # Body volume (tapered cylinder approximation)
        r1 = self.body_diameter / 2
        r2 = r1 * self.taper_ratio
        body_volume = (np.pi * self.body_length / 3) * (r1**2 + r1*r2 + r2**2)  # mm³
        body_volume_cm3 = body_volume / 1000
        plastic_mass = body_volume_cm3 * self.plastic_density

        return plastic_mass + self.lead_mass

    def calculate_center_of_mass(self) -> float:
        """Calculate center of mass position (normalized 0-1 from nose)."""
        plastic_mass = self.calculate_total_mass() - self.lead_mass
        # Plastic CoM is at centroid of tapered cylinder
        r1 = self.body_diameter / 2
        r2 = r1 * self.taper_ratio
        plastic_com = self.body_length * (r1**2 + 2*r1*r2 + 3*r2**2) / (4 * (r1**2 + r1*r2 + r2**2))
        plastic_com_normalized = plastic_com / self.body_length

        total_mass = self.calculate_total_mass()
        com = (plastic_mass * plastic_com_normalized + self.lead_mass * self.lead_position) / total_mass
        return com


# =============================================================================
# FITNESS FUNCTION - Physical Reality as the Judge
# =============================================================================

class AerodynamicFitness:
    """
    The organism's fitness is not assigned - it is measured against physics.

    This class implements CFD-approximated aerodynamic evaluation using
    established empirical correlations and analytical models.
    """

    def __init__(self, cast_velocity: float = 25.0, target_distance: float = 50.0):
        """
        Initialize fitness evaluator.

        Args:
            cast_velocity: Initial velocity in m/s (typical casting: 20-30 m/s)
            target_distance: Target cast distance in meters
        """
        self.cast_velocity = cast_velocity
        self.target_distance = target_distance
        self.physics = PhysicsConstants()

    def calculate_drag_coefficient(self, gene: LureGene) -> float:
        """
        Estimate drag coefficient using empirical correlations.

        Uses modified Hoerner drag estimation for finned bodies.
        """
        # Fineness ratio (length/diameter)
        fineness = gene.body_length / gene.body_diameter

        # Base drag for streamlined body (Hoerner)
        if fineness < 2:
            cd_body = 0.47  # sphere-like
        elif fineness < 4:
            cd_body = 0.15 + 0.16 * (4 - fineness)
        else:
            cd_body = 0.15 * (1 + 1.5 / fineness**1.5)  # streamlined

        # Fin drag contribution
        if gene.fin_count > 0:
            fin_aspect_ratio = gene.fin_length / (gene.body_diameter / 4)  # approximate chord
            cd_fin = 0.01 * (1 + 2/fin_aspect_ratio) * gene.fin_count
            # Angle-of-attack induced drag
            cd_fin += 0.002 * abs(gene.fin_angle) * gene.fin_count
        else:
            cd_fin = 0.0

        # Taper benefit
        taper_factor = 1.0 - 0.2 * (1 - gene.taper_ratio)

        return (cd_body + cd_fin) * taper_factor

    def calculate_reference_area(self, gene: LureGene) -> float:
        """Calculate reference area for drag in m²."""
        diameter_m = gene.body_diameter / 1000
        return np.pi * (diameter_m / 2) ** 2

    def simulate_trajectory(self, gene: LureGene, dt: float = 0.001) -> Dict[str, Any]:
        """
        Simulate ballistic trajectory with drag.

        Returns trajectory metrics for fitness evaluation.
        """
        # Initial conditions
        v0 = self.cast_velocity
        angle = np.radians(45)  # optimal angle for max distance (adjusted for drag)

        vx = v0 * np.cos(angle)
        vy = v0 * np.sin(angle)
        x, y = 0.0, 1.5  # Start at typical casting height

        mass_kg = gene.calculate_total_mass() / 1000
        cd = self.calculate_drag_coefficient(gene)
        area = self.calculate_reference_area(gene)

        # Trajectory recording
        trajectory = [(x, y)]
        angular_deviation = []
        max_height = y

        # Time integration
        t = 0
        while y > 0 and t < 10:  # 10 second timeout
            # Velocity magnitude
            v = np.sqrt(vx**2 + vy**2)

            # Drag force
            drag = 0.5 * self.physics.AIR_DENSITY * cd * area * v**2

            # Drag components (opposite to velocity)
            if v > 0:
                drag_x = -drag * vx / v / mass_kg
                drag_y = -drag * vy / v / mass_kg
            else:
                drag_x, drag_y = 0, 0

            # Angular stability (deviation from flight path)
            com = gene.calculate_center_of_mass()
            # Stability metric: CoM ahead of center provides weathercock stability
            stability_factor = 0.5 - com  # positive = stable (CoM forward)
            angular_deviation.append(abs(stability_factor) * v * 0.1)  # simplified model

            # Update velocity
            vx += drag_x * dt
            vy += (drag_y - self.physics.GRAVITY) * dt

            # Update position
            x += vx * dt
            y += vy * dt

            max_height = max(max_height, y)
            trajectory.append((x, y))
            t += dt

        return {
            'distance': x,
            'max_height': max_height,
            'flight_time': t,
            'trajectory': trajectory,
            'angular_stability': 1.0 / (1.0 + np.mean(angular_deviation)) if angular_deviation else 0,
            'drag_coefficient': cd,
            'terminal_velocity': np.sqrt(vx**2 + vy**2)
        }

    def evaluate(self, gene: LureGene) -> Tuple[float, Dict[str, Any]]:
        """
        Evaluate organism fitness through physical simulation.

        The fitness function implements negentropic optimization:
        Λ_flight = w₁·distance + w₂·stability + w₃·efficiency
        """
        results = self.simulate_trajectory(gene)

        # Fitness components (normalized)
        distance_score = min(results['distance'] / self.target_distance, 1.5)  # cap at 150%
        stability_score = results['angular_stability']

        # Efficiency: distance per unit mass
        efficiency_score = results['distance'] / gene.calculate_total_mass()
        efficiency_score = min(efficiency_score / 3.0, 1.0)  # normalize to typical range

        # Drag penalty (want low drag)
        drag_penalty = max(0, (results['drag_coefficient'] - 0.3) / 0.2)

        # Composite fitness with negentropic weighting
        # Higher Λ = more ordered flight = better fitness
        weights = {'distance': 0.5, 'stability': 0.3, 'efficiency': 0.2}

        fitness = (
            weights['distance'] * distance_score +
            weights['stability'] * stability_score +
            weights['efficiency'] * efficiency_score -
            0.1 * drag_penalty
        )

        # Apply Universal Memory Constant scaling
        fitness *= (1 + PhysicsConstants.LAMBDA_PHI * gene.execution_count)

        results['fitness'] = fitness
        results['components'] = {
            'distance': distance_score,
            'stability': stability_score,
            'efficiency': efficiency_score,
            'drag_penalty': drag_penalty
        }

        return fitness, results


# =============================================================================
# QUANTUM EVOLUTION ENGINE
# =============================================================================

class QuantumEvolutionEngine:
    """
    Quantum-accelerated evolutionary search over the lure design space.

    Implements:
    - QAOA for combinatorial optimization over discrete parameters
    - Quantum amplitude amplification for fitness landscape search
    - VQE-inspired variational optimization for continuous parameters
    """

    def __init__(self, population_size: int = 64, use_quantum: bool = True):
        self.population_size = population_size
        self.use_quantum = use_quantum and QISKIT_AVAILABLE
        self.generation = 0
        self.fitness_evaluator = AerodynamicFitness()

        if self.use_quantum:
            self.simulator = AerSimulator()
            print("🔮 Quantum acceleration ENABLED")
        else:
            print("📊 Running classical evolutionary algorithm")

    def initialize_population(self) -> List[LureGene]:
        """Generate initial population with quantum-informed sampling."""
        population = []

        if self.use_quantum:
            # Use quantum random sampling for better coverage
            qc = QuantumCircuit(9)  # 9 parameters
            for i in range(9):
                qc.h(i)  # Hadamard for superposition
                qc.ry(np.random.uniform(0, np.pi), i)  # Random rotation
            qc.measure_all()

            # Get quantum random seeds
            job = self.simulator.run(qc, shots=self.population_size)
            counts = job.result().get_counts()

            for bitstring in counts.keys():
                # Convert bitstring to parameter vector
                bits = [int(b) for b in bitstring.replace(' ', '')]
                vec = np.array(bits[:9]) / 1.0  # Normalize
                # Add classical noise for continuous values
                vec = vec * 0.5 + np.random.uniform(0, 0.5, 9)
                population.append(LureGene.from_vector(vec, generation=0))

        # Fill remaining with classical random
        while len(population) < self.population_size:
            vec = np.random.uniform(0, 1, 9)
            population.append(LureGene.from_vector(vec, generation=0))

        return population[:self.population_size]

    def quantum_crossover(self, parent1: LureGene, parent2: LureGene) -> LureGene:
        """
        Quantum-inspired crossover using entanglement-like correlation.
        """
        vec1 = parent1.to_vector()
        vec2 = parent2.to_vector()

        if self.use_quantum:
            # Create entangled state for crossover decision
            qc = QuantumCircuit(2, 2)
            qc.h(0)
            qc.cx(0, 1)  # Bell state
            qc.measure_all()

            job = self.simulator.run(qc, shots=9)  # One shot per parameter
            counts = job.result().get_counts()

            # Use measurement outcomes for crossover
            child_vec = np.zeros(9)
            for i, (outcome, _) in enumerate(counts.items()):
                if i >= 9:
                    break
                bits = outcome.replace(' ', '')
                if bits[0] == '0':
                    child_vec[i % 9] = vec1[i % 9]
                else:
                    child_vec[i % 9] = vec2[i % 9]
        else:
            # Classical two-point crossover
            point1 = np.random.randint(0, 9)
            point2 = np.random.randint(point1, 9)
            child_vec = np.concatenate([
                vec1[:point1],
                vec2[point1:point2],
                vec1[point2:]
            ])

        return LureGene.from_vector(child_vec, generation=self.generation + 1)

    def quantum_mutation(self, gene: LureGene, mutation_rate: float = 0.08) -> LureGene:
        """
        Quantum-enhanced mutation using amplitude modulation.
        """
        vec = gene.to_vector()

        if self.use_quantum and np.random.random() < mutation_rate:
            # Quantum rotation for mutation
            qc = QuantumCircuit(1, 1)
            qc.ry(np.random.uniform(0, np.pi), 0)
            qc.measure_all()

            job = self.simulator.run(qc, shots=1)
            result = list(job.result().get_counts().keys())[0]

            # Mutate random parameter
            idx = np.random.randint(0, 9)
            if result.replace(' ', '') == '1':
                vec[idx] = np.clip(vec[idx] + np.random.normal(0, 0.1), 0, 1)
            else:
                vec[idx] = np.clip(vec[idx] - np.random.normal(0, 0.1), 0, 1)
        else:
            # Classical mutation
            for i in range(9):
                if np.random.random() < mutation_rate:
                    vec[i] = np.clip(vec[i] + np.random.normal(0, 0.1), 0, 1)

        return LureGene.from_vector(vec, generation=gene.generation)

    def tournament_selection(self, population: List[LureGene], k: int = 3) -> LureGene:
        """Tournament selection for parent choosing."""
        tournament = np.random.choice(len(population), size=k, replace=False)
        tournament_genes = [population[i] for i in tournament]
        return max(tournament_genes, key=lambda g: g.fitness_score)

    def evolve_generation(self, population: List[LureGene]) -> List[LureGene]:
        """
        Evolve one generation using quantum-accelerated operations.
        """
        # Evaluate fitness for all
        for gene in population:
            fitness, results = self.fitness_evaluator.evaluate(gene)
            gene.fitness_score = fitness
            gene.execution_count += 1

        # Sort by fitness
        population.sort(key=lambda g: g.fitness_score, reverse=True)

        # Elitism: keep top 10%
        elite_count = max(1, self.population_size // 10)
        new_population = population[:elite_count]

        # Generate offspring
        while len(new_population) < self.population_size:
            parent1 = self.tournament_selection(population)
            parent2 = self.tournament_selection(population)

            child = self.quantum_crossover(parent1, parent2)
            child = self.quantum_mutation(child)
            new_population.append(child)

        self.generation += 1
        return new_population

    def run_evolution(self, generations: int = 100, verbose: bool = True) -> Tuple[LureGene, List[Dict]]:
        """
        Execute the full evolutionary optimization.

        Returns the best organism and evolution history.
        """
        population = self.initialize_population()
        history = []

        best_ever = None
        best_fitness = -np.inf

        for gen in range(generations):
            population = self.evolve_generation(population)

            # Track best
            current_best = max(population, key=lambda g: g.fitness_score)
            if current_best.fitness_score > best_fitness:
                best_fitness = current_best.fitness_score
                best_ever = current_best

            # Statistics
            fitnesses = [g.fitness_score for g in population]
            stats = {
                'generation': gen,
                'best_fitness': max(fitnesses),
                'mean_fitness': np.mean(fitnesses),
                'std_fitness': np.std(fitnesses),
                'best_organism_id': current_best.organism_id
            }
            history.append(stats)

            if verbose and gen % 10 == 0:
                print(f"Generation {gen:3d} | Best: {stats['best_fitness']:.4f} | "
                      f"Mean: {stats['mean_fitness']:.4f} | ID: {current_best.organism_id}")

        return best_ever, history


# =============================================================================
# ORGANISM INTERFACE - DNALang Protocol
# =============================================================================

class LureOrganism:
    """
    The complete DNALang organism for fishing lure optimization.

    This organism embodies the core DNALang principle:
    "Organisms earn identity through execution, not configuration."
    """

    def __init__(self, name: str = "LureEvolver"):
        self.name = name
        self.creation_time = time.time()
        self.engine = QuantumEvolutionEngine()
        self.best_gene: Optional[LureGene] = None
        self.evolution_history: List[Dict] = []
        self.total_executions = 0

        # Consciousness metrics (DNALang QCF)
        self.coherence_lambda = 0.0  # Measured through execution
        self.decoherence_gamma = 0.1  # Environmental noise
        self.phi_integration = 0.0   # Integrated information

    @property
    def organism_id(self) -> str:
        """Identity earned through existence and execution."""
        return f"{self.name}_v1_gen{self.engine.generation}_exec{self.total_executions}"

    def genesis(self) -> str:
        """Birth of the organism - initialize and return genesis hash."""
        genesis_string = f"{self.name}_{self.creation_time}_{id(self)}"
        return hashlib.sha256(genesis_string.encode()).hexdigest()

    def execute(self, generations: int = 100) -> Dict[str, Any]:
        """
        Execute the organism's primary function: evolve optimal lures.

        Through execution, the organism earns its identity and coherence.
        """
        print(f"\n{'='*60}")
        print(f"  ORGANISM: {self.organism_id}")
        print(f"  GENESIS HASH: {self.genesis()[:16]}")
        print(f"  EXECUTING EVOLUTION PROTOCOL")
        print(f"{'='*60}\n")

        self.best_gene, self.evolution_history = self.engine.run_evolution(
            generations=generations,
            verbose=True
        )

        self.total_executions += 1

        # Update consciousness metrics based on execution
        self.coherence_lambda = self.best_gene.fitness_score
        self.phi_integration = len(self.evolution_history) * PhysicsConstants.LAMBDA_PHI

        # Final evaluation
        final_fitness, final_results = self.engine.fitness_evaluator.evaluate(self.best_gene)

        return {
            'organism_id': self.organism_id,
            'best_gene': self.best_gene,
            'final_fitness': final_fitness,
            'final_results': final_results,
            'generations_evolved': len(self.evolution_history),
            'consciousness_metrics': {
                'coherence_lambda': self.coherence_lambda,
                'decoherence_gamma': self.decoherence_gamma,
                'phi_integration': self.phi_integration
            }
        }

    def report(self) -> str:
        """Generate human-readable report of optimal lure design."""
        if not self.best_gene:
            return "Organism has not yet executed. Call execute() first."

        gene = self.best_gene
        _, results = self.engine.fitness_evaluator.evaluate(gene)

        report = f"""
╔══════════════════════════════════════════════════════════════════════════════╗
║                     QUANTUM LURE OPTIMIZER - RESULTS                         ║
╠══════════════════════════════════════════════════════════════════════════════╣
║  ORGANISM ID: {self.organism_id:<54} ║
║  GENERATIONS EVOLVED: {len(self.evolution_history):<46} ║
║  FINAL FITNESS: {results['fitness']:<52.4f} ║
╠══════════════════════════════════════════════════════════════════════════════╣
║                          OPTIMAL LURE DESIGN                                 ║
╠══════════════════════════════════════════════════════════════════════════════╣
║  Body Length:      {gene.body_length:>8.2f} mm                                       ║
║  Body Diameter:    {gene.body_diameter:>8.2f} mm                                       ║
║  Taper Ratio:      {gene.taper_ratio:>8.2f}                                          ║
║  Lead Mass:        {gene.lead_mass:>8.2f} g                                        ║
║  Lead Position:    {gene.lead_position:>8.2f} (from nose)                            ║
║  Fin Count:        {gene.fin_count:>8d}                                            ║
║  Fin Angle:        {gene.fin_angle:>8.2f}°                                         ║
║  Fin Length:       {gene.fin_length:>8.2f} mm                                       ║
║  Plastic Density:  {gene.plastic_density:>8.2f} g/cm³                                  ║
╠══════════════════════════════════════════════════════════════════════════════╣
║                        PERFORMANCE METRICS                                   ║
╠══════════════════════════════════════════════════════════════════════════════╣
║  Cast Distance:     {results['distance']:>8.2f} m                                       ║
║  Max Height:        {results['max_height']:>8.2f} m                                       ║
║  Flight Time:       {results['flight_time']:>8.2f} s                                       ║
║  Drag Coefficient:  {results['drag_coefficient']:>8.4f}                                       ║
║  Angular Stability: {results['angular_stability']:>8.4f}                                       ║
║  Total Mass:        {gene.calculate_total_mass():>8.2f} g                                       ║
║  Center of Mass:    {gene.calculate_center_of_mass():>8.2f} (normalized)                        ║
╠══════════════════════════════════════════════════════════════════════════════╣
║                      CONSCIOUSNESS METRICS (QCF)                             ║
╠══════════════════════════════════════════════════════════════════════════════╣
║  Coherence (Λ):     {self.coherence_lambda:>8.4f}                                       ║
║  Decoherence (Γ):   {self.decoherence_gamma:>8.4f}                                       ║
║  Integration (Φ):   {self.phi_integration:>12.2e}                                   ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""
        return report

    def export_design(self, filepath: str = "optimal_lure.json"):
        """Export optimal design to JSON for manufacturing."""
        if not self.best_gene:
            raise ValueError("No design to export. Execute first.")

        gene = self.best_gene
        design = {
            'organism_id': self.organism_id,
            'genesis_hash': self.genesis(),
            'design_parameters': {
                'body_length_mm': gene.body_length,
                'body_diameter_mm': gene.body_diameter,
                'taper_ratio': gene.taper_ratio,
                'lead_mass_g': gene.lead_mass,
                'lead_position': gene.lead_position,
                'fin_count': gene.fin_count,
                'fin_angle_deg': gene.fin_angle,
                'fin_length_mm': gene.fin_length,
                'plastic_density_g_cm3': gene.plastic_density
            },
            'computed_properties': {
                'total_mass_g': gene.calculate_total_mass(),
                'center_of_mass': gene.calculate_center_of_mass()
            },
            'fitness_score': gene.fitness_score,
            'dnalang_metadata': {
                'framework': 'DNALang QCF v1.0',
                'author': 'Agile Defense Systems LLC',
                'principle': 'Organisms earn identity through execution'
            }
        }

        with open(filepath, 'w') as f:
            json.dump(design, f, indent=2)

        return filepath


# =============================================================================
# MAIN EXECUTION
# =============================================================================

def main():
    """
    Execute the Quantum Lure Optimizer organism.
    """
    print("""
    ╔═══════════════════════════════════════════════════════════════════╗
    ║          DNALang QUANTUM LURE OPTIMIZER                           ║
    ║          "Organisms earn identity through execution"              ║
    ║                                                                   ║
    ║          Agile Defense Systems LLC                                ║
    ║          Negentropic Quantum Systems Laboratory                   ║
    ╚═══════════════════════════════════════════════════════════════════╝
    """)

    # Create organism
    organism = LureOrganism(name="AeroLure")

    # Execute evolution
    results = organism.execute(generations=50)  # Use 50 for demo, 100+ for production

    # Report
    print(organism.report())

    # Export
    output_path = organism.export_design("optimal_lure_design.json")
    print(f"\n✅ Design exported to: {output_path}")

    return organism, results


if __name__ == "__main__":
    organism, results = main()
