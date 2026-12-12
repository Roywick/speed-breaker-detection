import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  LabelList,
} from "recharts";
export default function Chart({
  metrics,
}: {
  metrics: { name: string; value: number }[];
}) {
  return (
    <ResponsiveContainer width="100%" height={265}>
      <BarChart
        layout="vertical"
        data={metrics}
        margin={{ right: 48, left: 0 }}
      >
        <XAxis type="number" domain={[0, 100]} hide />
        <YAxis
          type="category"
          dataKey="name"
          width={104}
          tick={{ fill: "var(--text)", fontSize: 12 }}
          interval={0}
        />
        <Bar dataKey="value" fill="#12bfa9" radius={5} barSize={19}>
          <LabelList position="right" fill="var(--text)" fontSize={12} />
        </Bar>
      </BarChart>
    </ResponsiveContainer>
  );
}
